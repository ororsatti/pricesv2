from psycopg import Connection
from price_item import PriceItem


def insert_product(conn: Connection, item_price: PriceItem):
    with conn.cursor() as cursor:
        cursor.execute(
            "INSERT INTO products (id, name, quantity, unit_of_measure, manufacture_name)"
            "VALUES (%s, %s, %s, %s, %s) ON CONFLICT (id) DO NOTHING",
            (
                item_price.code,
                item_price.name,
                item_price.total_quantity,
                item_price.unit_of_measure,
                item_price.manufacturer,
            ),
        )


def insert_product_many(conn: Connection, items: list[PriceItem]):
    with conn.cursor() as cursor:
        cursor.executemany(
            "INSERT INTO products (id, name, quantity, unit_of_measure, manufacture_name)"
            "VALUES (%s, %s, %s, %s, %s) ON CONFLICT (id) DO NOTHING",
            [
                (
                    item_price.code,
                    item_price.name,
                    item_price.total_quantity,
                    item_price.unit_of_measure,
                    item_price.manufacturer,
                )
                for item_price in items
            ],
        )
