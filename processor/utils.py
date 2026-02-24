import os
import pika


FILE_PROCESSING_QUEUE = "file_processing"
CHUNKED_PROCESSING_QUEUE = "chunked_processing"

RABBIT_USER = os.getenv("RABBIT_USER", default="b4nny")
RABBIT_PASSWORD = os.getenv("RABBIT_USER", default="b4nny")


def connect_to_rabbitmq():
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(
            "localhost", credentials=pika.PlainCredentials(RABBIT_USER, RABBIT_PASSWORD)
        )
    )
    channel = connection.channel()
    channel.queue_declare(queue=FILE_PROCESSING_QUEUE)
    channel.queue_declare(queue=CHUNKED_PROCESSING_QUEUE)

    return channel
