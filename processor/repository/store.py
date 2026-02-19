from psycopg import Connection


def insert_store(
    conn: Connection, store_id: str, chain_id: str, chain_name: str | None = None
):
    with conn.cursor() as cursor:
        # TODO: add all fields for stores
        cursor.execute(
            "INSERT INTO stores (id,chain_id) VALUES (%s, %s) ON CONFLICT (id,chain_id) DO NOTHING",
            (
                store_id,
                chain_id,
            ),
        )
