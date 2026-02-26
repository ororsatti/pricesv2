import json
import os
from pathlib import Path
from typing import Any
import typesense
from typesense.types.collection import CollectionCreateSchema

from repository.db import db_pool
from repository.product import paginate_products


TYPESENSE_API_KEY = os.getenv("TYPESENSE_API_KEY", "xyz")
TYPESENSE_SCHEMA_FOLDER_PATH = os.path.abspath(
    os.getenv("TYPESENSE_SCHEMA_FOLDER_PATH", "../typesense-schema/")
)


def load_schemas() -> list[CollectionCreateSchema]:
    schema_folder_path = Path(TYPESENSE_SCHEMA_FOLDER_PATH)
    if not schema_folder_path.exists():
        raise Exception("Failed to load typesense schemas folder: folder not found")
    if not schema_folder_path.is_dir():
        raise Exception("Failed to load typesense schemas folder: not a folder")

    schema_files = [
        os.path.join(TYPESENSE_SCHEMA_FOLDER_PATH, file_path)
        for file_path in schema_folder_path.iterdir()
    ]

    return [json.load(open(schema_file_path, "r")) for schema_file_path in schema_files]


def create_missing_schemas(
    ts_client: typesense.Client, schemas: list[CollectionCreateSchema]
):
    existing_collections = ts_client.collections.retrieve()

    for schema in schemas:
        if not any(
            schema["name"] == collection["name"] for collection in existing_collections
        ):
            ts_client.collections.create(schema)


def main():
    client = typesense.Client(
        {
            "api_key": TYPESENSE_API_KEY,
            "nodes": [{"host": "localhost", "port": "8108", "protocol": "http"}],
            "connection_timeout_seconds": 2,
        }
    )

    schemas = load_schemas()
    create_missing_schemas(client, schemas)

    with db_pool.connection() as db_conn:
        has_more = True
        page = 0
        limit = 5000
        products, has_more = paginate_products(db_conn, 1, 3)
        print([product.to_typesense_document() for product in products])
        # while has_more:
        #     products, has_more = paginate_products(db_conn, limit, page)
        #
        #     client.collections["products"].documents.create_many(
        #         [product.to_typesense_document() for product in products]
        #     )
        #
        #     page += 1

    client.api_call.close()


if __name__ == "__main__":
    main()
