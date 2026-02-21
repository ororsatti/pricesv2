import json
import logging
from typing import Any
from pika.adapters.blocking_connection import BlockingChannel

from price_item import PriceItem
import price_item
from repository.db import db_pool
from repository.chain import insert_chain
from repository.product import insert_product, insert_product_many
from repository.product_price import insert_product_price, insert_product_price_many
from repository.store import insert_store


logger = logging.getLogger(__name__)


def parse_job_body(job_body: dict[str, Any]) -> tuple[str, str, list[PriceItem]] | None:
    chain_id = job_body.get("chain_id")
    store_id = job_body.get("store_id")

    if chain_id is None:
        return None

    if store_id is None:
        return None

    raw_items = job_body.get("items")
    if raw_items is None or not isinstance(raw_items, list):
        return None

    return (chain_id, store_id, [PriceItem.from_dict(item) for item in raw_items])


def chunk_processing_job(ch: BlockingChannel, method, properties, body: bytes) -> None:
    job_body: dict[str, Any] = json.loads(body.decode("utf-8"))

    try:
        tvalues = parse_job_body(job_body)
        if tvalues is None:
            logger.error("could not parse job body", {"job_body": job_body})
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
            return

        chain_id, store_id, price_items = tvalues
        logger.debug(
            f"got chain_id:{chain_id} store_id:{store_id} items: {len(price_items)}"
        )

        with db_pool.connection() as conn:
            insert_chain(conn, chain_id=chain_id)
            insert_store(conn, store_id=store_id, chain_id=chain_id)
            insert_product_many(conn, items=price_items)
            insert_product_price_many(
                conn, store_id=store_id, chain_id=chain_id, items=price_items
            )

            conn.commit()
        return ch.basic_ack(delivery_tag=method.delivery_tag)
    except Exception as e:
        logger.error("could not parse job body", {"job_body": job_body})
        ch.basic_nack(delivery_tag=method.delivery_tag)
        return
