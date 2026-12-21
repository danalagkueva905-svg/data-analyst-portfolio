"""Paginated synthetic API -> raw records -> typed facts -> daily sales mart.

SQLite is the runnable demo. The PostgreSQL route uses identical transformations
with schema-qualified table names and psycopg placeholders.
"""
import csv, json, sqlite3, os, time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
from urllib.error import HTTPError, URLError
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from threading import Thread
from contextlib import contextmanager
from common import ROOT,OUT
FIELDS=["date","sku","marketplace","units_sold","revenue","commission","cogs","logistics","handling","ad_spend","contribution"]

def read_source():
    with open(ROOT/"data/daily_sales.csv",newline="") as f:return list(csv.DictReader(f))
@contextmanager
def mock_api(rows):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            from urllib.parse import urlparse,parse_qs
            q=parse_qs(urlparse(self.path).query)
            offset=int(q.get("offset",[0])[0]);limit=min(500,int(q.get("limit",[500])[0]))
            page=rows[offset:offset+limit]
            body=json.dumps({"items":page,"next_offset":offset+limit if offset+limit<len(rows) else None}).encode()
            self.send_response(200);self.send_header("Content-Type","application/json");self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body)
        def log_message(self,*args):pass
    server=ThreadingHTTPServer(("127.0.0.1",0),Handler);t=Thread(target=server.serve_forever,daemon=True);t.start()
    try:yield f"http://127.0.0.1:{server.server_port}/sales"
    finally:server.shutdown();server.server_close();t.join()
def extract(url,page_size=500):
    records=[];offset=0;seen=set()
    while offset is not None:
        if offset in seen:raise ValueError("Repeated pagination cursor")
        seen.add(offset)
        for attempt in range(3):
            try:
                with urlopen(url+"?"+urlencode({"offset":offset,"limit":page_size}),timeout=10) as response:r=json.load(response)
                break
            except (HTTPError,URLError,TimeoutError):
                if attempt==2:raise
                time.sleep(.25*2**attempt)
        records.extend(r["items"]);offset=r["next_offset"]
    return records
def validate(rows):
    ids=set();core=[]
    for r in rows:
        key=tuple(r[k] for k in FIELDS[:3])
        if key in ids:raise ValueError("Duplicate source grain: "+str(key))
        ids.add(key)
        units=int(r["units_sold"])
        nums=[float(r[k]) for k in FIELDS[4:]]
        if units<0 or any(x<0 for x in nums[:-1]):raise ValueError("Negative measures")
        if abs(nums[0]-sum(nums[1:-1])-nums[-1])>.011:raise ValueError("Contribution reconciliation failed")
        core.append((*key,units,*nums))
    if not core:raise ValueError("Empty batch")
    return core
def load(conn,rows,pg=False):
    core=validate(rows)
    raw,typed,mart=("raw.sales","core.sales","mart.daily_sales") if pg else ("raw_sales","core_sales","mart_daily_sales")
    mark="%s" if pg else "?"
    cur=conn.cursor()
    try:
        if pg:
            for cmd in ("CREATE SCHEMA IF NOT EXISTS raw","CREATE SCHEMA IF NOT EXISTS core","CREATE SCHEMA IF NOT EXISTS mart"):cur.execute(cmd)
        cur.execute(f"CREATE TABLE IF NOT EXISTS {raw}(date TEXT, sku TEXT, marketplace TEXT, payload TEXT NOT NULL, PRIMARY KEY(date,sku,marketplace))")
        cur.execute(f"CREATE TABLE IF NOT EXISTS {typed}(date TEXT,sku TEXT,marketplace TEXT,units_sold INTEGER,revenue NUMERIC,commission NUMERIC,cogs NUMERIC,logistics NUMERIC,handling NUMERIC,ad_spend NUMERIC,contribution NUMERIC,PRIMARY KEY(date,sku,marketplace))")
        cur.execute(f"CREATE TABLE IF NOT EXISTS {mart}(date TEXT, marketplace TEXT, units_sold INTEGER, revenue NUMERIC, contribution NUMERIC, PRIMARY KEY(date,marketplace))")
        cur.executemany(f"INSERT INTO {raw} VALUES({','.join([mark]*4)}) ON CONFLICT(date,sku,marketplace) DO UPDATE SET payload=excluded.payload",[(r["date"],r["sku"],r["marketplace"],json.dumps(r)) for r in rows])
        update=",".join(f"{k}=excluded.{k}" for k in FIELDS[3:])
        cur.executemany(f"INSERT INTO {typed} VALUES({','.join([mark]*len(FIELDS))}) ON CONFLICT(date,sku,marketplace) DO UPDATE SET {update}",core)
        cur.execute(f"DELETE FROM {mart}")
        cur.execute(f"INSERT INTO {mart} SELECT date,marketplace,SUM(units_sold),SUM(revenue),SUM(contribution) FROM {typed} GROUP BY date,marketplace")
        cur.execute(f"SELECT COUNT(*),SUM(revenue),SUM(contribution) FROM {typed}");facts=cur.fetchone()
        cur.execute(f"SELECT COUNT(*),SUM(revenue),SUM(contribution) FROM {mart}");m=cur.fetchone()
        if abs(float(facts[1])-float(m[1]))>.01 or abs(float(facts[2])-float(m[2]))>.01:raise ValueError("Mart reconciliation failed")
        conn.commit()
        return {"input_rows":len(rows),"core_rows":facts[0],"mart_rows":m[0],"revenue":round(float(m[1]),2),"contribution":round(float(m[2]),2)}
    except Exception:
        conn.rollback();raise
    finally:cur.close()
def extract_mock():
    with mock_api(read_source()) as url:return extract(url)
def run_postgres():
    import psycopg
    with psycopg.connect(os.environ["MARKETPLACE_POSTGRES_DSN"]) as conn:return load(conn,extract_mock(),pg=True)
def main():
    rows=extract_mock()
    with sqlite3.connect(OUT/"demo.db") as conn:
        first=load(conn,rows);second=load(conn,rows);assert first==second
        with open(OUT/"mart_daily_sales.csv","w",newline="") as f:
            w=csv.writer(f);w.writerow(["date","marketplace","units_sold","revenue","contribution"]);w.writerows(conn.execute("SELECT * FROM mart_daily_sales ORDER BY date,marketplace"))
    (OUT/"load_audit.json").write_text(json.dumps({"first_load":first,"repeated_load":second,"idempotent":True},indent=2))
    print(json.dumps(first,indent=2))
if __name__=="__main__":main()
