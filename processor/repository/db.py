import logging
import os
from psycopg.conninfo import make_conninfo
from psycopg_pool import ConnectionPool

logger = logging.getLogger(__name__)

host = os.getenv("POSTGRES_HOST", "localhost")
user = os.getenv("POSTGRES_USER", "postgres")
password = os.getenv("POSTGRES_PASSWORD", "P4ssword!")
port = os.getenv("POSTGRES_PORT", "5332")
dbname = os.getenv("POSTGRES_DB", "prices")

connstr = make_conninfo(
    host=host, user=user, port=port, password=password, dbname=dbname
)

db_pool = ConnectionPool(conninfo=connstr)

with db_pool.connection() as conn:
    db_pool.check_connection(conn)
    logger.info("DB CONNECTED SUCCESSFULLY")
