import contextlib
import os

import psycopg2.pool

pool = psycopg2.pool.ThreadedConnectionPool(
    minconn=5,
    maxconn=20,  # Heroku limit
    dsn=os.environ["DATABASE_URL"],
)


@contextlib.contextmanager
def conn():
    c = pool.getconn()
    try:
        c.autocommit = True
        yield c
    finally:
        pool.putconn(c)


@contextlib.contextmanager
def cursor():
    with conn() as c:
        with c.cursor() as curs:
            yield curs


@contextlib.contextmanager
def txn():
    with conn() as c:
        # Using connection as context manager explicitly establishes a
        # transaction even in autocommit mode.
        with c:
            with c.cursor() as curs:
                yield curs
