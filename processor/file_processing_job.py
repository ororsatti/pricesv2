import json
import logging
import os
from pathlib import Path
from collections.abc import Generator
import xml.etree.ElementTree as ET

from pika import BasicProperties
from pika.adapters.blocking_connection import BlockingChannel

from price_item import PriceItem
from utils import CHUNKED_PROCESSING_QUEUE

CHUNK_SIZE = 500

# below that number you dont have enough chars to parse the xml file
MIN_CHARS_PARSABLE_FILE = 20

logger = logging.getLogger(__name__)


def get_header_info(file_path: Path) -> tuple[str, str] | None:
    tree = ET.parse(file_path)
    root = tree.getroot()

    chain_id = root.findtext("ChainId") or root.findtext("ChainID")
    if chain_id is None:
        return None

    store_id = root.findtext("StoreId") or root.findtext("StoreID")
    if store_id is None:
        return None

    return (chain_id, store_id)


def parse_price_file(file_path: Path) -> Generator[list[PriceItem]]:
    try:
        tree = ET.parse(file_path)
        root = tree.getroot()

        items_container = root.find("Items") or root.find("Products")
        if items_container is None:
            return

        chunk: list[PriceItem] = []
        count = 0

        for item in items_container.iter("Item") or items_container.iter("Product"):
            price_item = PriceItem.from_xml(item)
            if not price_item:
                logger.warning(
                    f"skipping item: {item.get('ItemCode')}, file: {file_path}"
                )
                continue

            chunk.append(price_item)
            count += 1

            if len(chunk) % CHUNK_SIZE == 0:
                yield chunk

                count = 0
                chunk = []

        if len(chunk) > 0:
            yield chunk
    except Exception as e:
        logger.error(f"Failed on file: {file_path}. Error: {e}")
        raise e


def publish_chunk(
    ch: BlockingChannel, chainid: str, storeid: str, chunk: list[PriceItem]
):
    payload = {
        "chain_id": chainid,
        "store_id": storeid,
        "items": [item.to_dict() for item in chunk],
    }

    ch.basic_publish(
        exchange="",
        routing_key=CHUNKED_PROCESSING_QUEUE,
        body=json.dumps(payload).encode("utf-8"),
        properties=BasicProperties(content_type="application/json", delivery_mode=2),
    )


def file_processing_job(ch: BlockingChannel, method, properties, body: bytes) -> None:
    file_path = Path(body.decode("utf-8"))

    if not file_path.exists():
        logger.error(f"File {file_path} does not exist")
        return ch.basic_ack(delivery_tag=method.delivery_tag)

    if os.path.getsize(file_path) <= MIN_CHARS_PARSABLE_FILE:
        os.unlink(file_path)
        logger.error(f"File {file_path} is empty")
        return ch.basic_ack(delivery_tag=method.delivery_tag)

    tvalues = get_header_info(file_path)
    if not tvalues:
        logger.error(f"Can not extract haeder values from {file_path}")
        return ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)

    chain_id, store_id = tvalues

    for chunk in parse_price_file(file_path):
        publish_chunk(ch, chain_id, store_id, chunk)
        logger.debug(f"Published chunk of {len(chunk)} rows for {chain_id}-{store_id}")

    os.unlink(file_path)
    return ch.basic_ack(delivery_tag=method.delivery_tag)
