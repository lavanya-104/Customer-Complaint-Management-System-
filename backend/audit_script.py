import sys
sys.stdout.reconfigure(encoding='utf-8')

# pyrefly: ignore[missing-import]
from sqlalchemy import inspect, text
from app.db.session import engine

insp = inspect(engine)
tables = insp.get_table_names()

with engine.connect() as conn:
    for tbl in tables:
        cols = [c['name'] for c in insp.get_columns(tbl)]
        print(f"\n=== Table: {tbl} ===")
        print(f"Columns: {cols}")
        rows = conn.execute(text(f'SELECT * FROM "{tbl}" LIMIT 2')).mappings().fetchall()
        for r in rows:
            # format values safely
            d = {k: (str(v) if v is not None else None) for k, v in dict(r).items()}
            print(d)
