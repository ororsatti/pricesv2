from psycopg import Connection, cursor
from psycopg_pool.abc import CT
from repository.db import conn, db_pool


def insert_chain(conn: Connection, chain_id: str, chain_name: str | None = None):
    with conn.cursor() as cursor:
        if chain_name is not None:
            cursor.execute(
                "INSERT INTO chains (id, name) VALUES (%s, %s) ON CONFLICT (id) DO NOTHING",
                (
                    chain_id,
                    chain_name,
                ),
            )
        else:
            cursor.execute(
                "INSERT INTO chains (id) VALUES (%s) ON CONFLICT (id) DO NOTHING",
                (chain_id,),
            )
