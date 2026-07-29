from contextlib import contextmanager
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.store.postgres import PostgresStore
from app.core.config import settings


@contextmanager
def get_checkpointer():
    with PostgresSaver.from_conn_string(str(settings.SQLALCHEMY_DATABASE_URI)) as saver:
        yield saver


@contextmanager
def get_store():
    with PostgresStore.from_conn_string(
        conn_string=str(settings.SQLALCHEMY_DATABASE_URI),
    ) as store:
        yield store
