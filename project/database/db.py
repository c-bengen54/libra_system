import logging, sys, time, os
import psycopg
from psycopg_pool import ConnectionPool

logging.basicConfig(level=logging.INFO, stream=sys.stdout,
                    format="%(asctime)s %(name)s %(levelname)s %(message)s")
logging.getLogger("psycopg.pool").setLevel(logging.DEBUG)

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not set")

# --- temporary: direct connection test, outside the pool ---
t0 = time.time()
try:
    with psycopg.connect(DATABASE_URL, connect_timeout=15) as c:
        c.execute("select 1")
    print(f"[dbtest] pid={os.getpid()} direct connect OK in {time.time()-t0:.2f}s", flush=True)
except Exception as e:
    print(f"[dbtest] pid={os.getpid()} direct connect FAILED after {time.time()-t0:.2f}s: {type(e).__name__}: {e}", flush=True)
# -----------------------------------------------------------

pool = ConnectionPool(
    DATABASE_URL,
    min_size=1,
    max_size=4,
    check=ConnectionPool.check_connection,
    timeout=10,
    kwargs={"connect_timeout": 10},
    open=True,
)

def _execute(query, params=None):
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, params)

def _fetch_all(query: str, params=None):
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, params)
            return cur.fetchall()
    
def _fetch_one(query:str, params=None):
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, params)
            return cur.fetchone()