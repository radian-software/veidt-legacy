import contextlib
import hashlib
import os
import uuid

import psycopg2.pool
import pypika
from pypika import PostgreSQLQuery as Query


TakeAdvisoryLock = pypika.CustomFunction("pg_advisory_xact_lock", ["key"])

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


def take_advisory_lock(txn, key):
    h = int(hashlib.md5(bytes(key, "utf-8")).hexdigest(), base=16) % (2 ** 63)
    txn.execute(str(Query.select(TakeAdvisoryLock(h))))


@contextlib.contextmanager
def txn(lock_key=None):
    with conn() as c:
        # Using connection as context manager explicitly establishes a
        # transaction even in autocommit mode.
        with c:
            with c.cursor() as curs:
                if lock_key:
                    take_advisory_lock(curs, lock_key)
                yield curs


# https://stackoverflow.com/a/44627863
@contextlib.contextmanager
def nested_txn(containing_txn):
    # Savepoint ID should not be quoted so we cannot use the standard
    # parameter substitution, must construct the parameter ourselves
    # with a known-safe value to interpolate.
    savepoint_id = "nested_txn_" + uuid.uuid4().hex
    try:
        containing_txn.execute(f"SAVEPOINT {savepoint_id}")
        yield
    except Exception:
        containing_txn.execute(f"ROLLBACK TO SAVEPOINT {savepoint_id}")
    else:
        containing_txn.execute(f"RELEASE SAVEPOINT {savepoint_id}")
