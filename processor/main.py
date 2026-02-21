import argparse
from datetime import datetime, timedelta
import logging
from multiprocessing import process
import os
from pathlib import Path
import sys

from il_supermarket_scarper.scrappers_factory import all_scrappers

from chunk_processing_job import chunk_processing_job
from constants import enabled_scrapers
from file_processing_job import file_processing_job, get_header_info, parse_price_file
from utils import (
    CHUNKED_PROCESSING_QUEUE,
    FILE_PROCESSING_QUEUE,
    connect_to_rabbitmq,
    connection,
)
from il_supermarket_scarper import FileTypesFilters, ScarpingTask, ScraperFactory
import psycopg


channel = connect_to_rabbitmq()

parser = argparse.ArgumentParser(description="start scraping task")
parser.add_argument(
    "--date", "-d", type=str, help="date to parse from in ISO format", default="latest"
)

logger = logging.getLogger(__name__)


def start_scraping_task(date: datetime):
    dump_path = Path("./dumps")

    # try:
    #     scraping_task = ScarpingTask(
    #         dump_folder_name=str(dump_path),
    #         files_types=[FileTypesFilters.PRICE_FILE.name],
    #         when_date=date,
    #         suppress_exception=True,
    #         enabled_scrapers=enabled_scrapers,
    #     )
    #     scraping_task.start()
    #
    # except BaseException as e:
    #     logger.error(f"Scraping failed: {e}")

    if dump_path.exists():
        folders = [f for f in dump_path.iterdir() if f.is_dir()]

        for folder in folders:
            xml_files = [
                f for f in folder.iterdir() if f.is_file() and f.suffix == ".xml"
            ]

            for file_path in xml_files:
                print(f"publishing {file_path}")
                channel.basic_publish(
                    exchange="",
                    routing_key=FILE_PROCESSING_QUEUE,
                    body=str(file_path.resolve()),
                )


def main():
    args = parser.parse_args()

    channel.basic_consume(
        queue=FILE_PROCESSING_QUEUE, on_message_callback=file_processing_job
    )

    channel.basic_consume(
        queue=CHUNKED_PROCESSING_QUEUE, on_message_callback=chunk_processing_job
    )

    if args.date == "latest" or not args.date:
        start_scraping_task(datetime.today())
    else:
        current_date = datetime.strptime(args.date, "%Y%m%d")
        while current_date <= datetime.today():
            start_scraping_task(date=current_date)
            current_date += timedelta(days=1)

    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        logger.warning("Stopping...")
        channel.stop_consuming()
    finally:
        connection.close()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s - %(name)s - %(levelname)s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[logging.StreamHandler(sys.stdout)],
    )

    logging.getLogger("psycopg").setLevel(logging.WARNING)
    logging.getLogger("pika").setLevel(logging.WARNING)

    main()
