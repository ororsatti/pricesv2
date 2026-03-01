from dataclasses import dataclass
from itertools import product
from psycopg import Connection
from psycopg.rows import TupleRow
from price_item import PriceItem
from product import Product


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


def update_product_description_many(conn: Connection, products: list[Product]):
    with conn.cursor() as cursor:
        cursor.executemany(
            "update products p set p.description=%s where p.id=%s",
            [(p.description, p.id) for p in products],
        )


def paginate_products(conn: Connection, limit: int, page: int):
    with conn.cursor() as cursor:
        start_at = page * limit

        cursor.execute(
            "SELECT * FROM products ORDER BY name LIMIT %s OFFSET %s",
            (limit + 1, start_at),
        )

        products = [Product.from_db_row(row) for row in cursor.fetchall()]

        return (products[:limit], len(products) > limit)
