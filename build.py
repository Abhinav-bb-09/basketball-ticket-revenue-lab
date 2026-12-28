from pathlib import Path
import duckdb
from src.ledger import make_inputs, audit

OUT = Path('outputs')
OUT.mkdir(exist_ok=True)
db = duckdb.connect()
db.execute("SET threads=4")
ledger,scans,inv = make_inputs(db)
facts = audit(db, ledger, scans, inv)
print(facts)
