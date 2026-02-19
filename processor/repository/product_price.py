from datetime import datetime, timezone
from psycopg import Connection
from price_item import PriceItem


def insert_product_price(
    conn: Connection, chain_id: str, store_id: str, item_price: PriceItem
):
    with conn.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO product_prices (
                product_id, chain_id, store_id, price, price_per_unit, price_updated_at
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (product_id, chain_id, store_id, price_updated_at) 
            DO NOTHING;
            """,
            (
                item_price.code,
                chain_id,
                store_id,
                item_price.price,
                item_price.unit_of_measure_price,
                datetime.fromtimestamp(item_price.price_update_date, timezone.utc),
            ),
        )


def insert_product_price_many(
    conn: Connection, chain_id: str, store_id: str, items: list[PriceItem]
):
    with conn.cursor() as cursor:
        cursor.executemany(
            """
            INSERT INTO product_prices (
                product_id, chain_id, store_id, price, price_per_unit, price_updated_at
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (product_id, chain_id, store_id, price_updated_at) 
            DO NOTHING;
            """,
            [
                (
                    item_price.code,
                    chain_id,
                    store_id,
                    item_price.price,
                    item_price.unit_of_measure_price,
                    datetime.fromtimestamp(item_price.price_update_date, timezone.utc),
                )
                for item_price in items
            ],
        )
