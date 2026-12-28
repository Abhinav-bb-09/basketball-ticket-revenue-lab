"""Render with the local Chromium browser and exercise all three pages."""

import csv
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

with sync_playwright() as w:
    browser = w.chromium.launch(
        executable_path=os.environ.get("CHROMIUM_PATH"), args=["--no-sandbox"]
    )

    for size in [1440, 1024, 390]:
        p = browser.new_page(
            viewport={"width": size, "height": 950 if size > 400 else 844}
        )
        errors = []
        p.on("pageerror", lambda e, errors=errors: errors.append(str(e)))
        p.goto(Path("outputs/Ticketing_Lab.html").resolve().as_uri())
        assert not errors, errors

        def check(name, p=p, size=size):
            assert not any(
                w in p.locator("body").inner_text()
                for w in ["NaN", "undefined", "Infinity"]
            )
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), name
            p.screenshot(path=f"outputs/{name}{size}.png", full_page=True)
            if size == 1440 and name == "overview":
                p.screenshot(path="docs/overview.jpg", quality=84, full_page=True)

        check("overview")
        p.locator(".tablebox .link").first.click()
        assert p.locator("h1").inner_text() == "Seating intelligence"
        p.locator(".controls button").click()
        p.locator(".hero .secondary").click()
        p.locator(".block").first.hover()
        assert p.locator(".tip").is_visible()
        p.locator('select[aria-label="Color sections by"]').select_option("action")
        p.locator(".block").nth(22).click()
        check("arena")
        p.locator(".card .go").click()
        assert "1,991" in p.locator("#choice").inner_text()
        check("pricing")
        p.locator("#resp").fill("0")
        assert "Hold the list price" in p.locator("#choice").inner_text()
        p.locator("#off").fill("20")
        assert "Below floor" in p.locator("#offers").inner_text()
        p.locator('select[aria-label="Select game"]').select_option("55")
        p.locator('select[aria-label="Select section"]').select_option("102")
        p.locator(".mini").click()
        assert "Hold the list price" in p.locator("#choice").inner_text()
        p.locator(".controls button").click()
        assert p.evaluate("[gid,sec,off,resp,page]") == [74, 211, 10, 100, 0]
        assert not errors, errors
        print("UI passed", size)
    cases = p.evaluate(
        "rows.flatMap(r=>compare(r).q.map(x=>[r.game_id,r.section,x.action,x.need,x.base,x.low,x.high,x.reason,compare(r).best.action===x.action]))"
    )
    expected = {
        (int(r["game_id"]), int(r["section"]), r["action"]): r
        for r in csv.DictReader(Path("outputs/scenarios.csv").read_text().splitlines())
    }
    assert len(cases) == len(expected) == 2016
    for gid, s, a, n, b, l, h, reason, chosen in cases:
        r = expected[gid, s, a]
        assert [n, b, l, h] == [
            float(r[k]) for k in ["extra_needed", "base", "low", "high"]
        ]
        assert reason == r["reason"] and chosen == (r["chosen"] == "True")
    print("JS and SQL/Python agree on all 2016 cases")
    browser.close()
