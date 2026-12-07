"""Conexão SQLite por requisição (flask.g) e fronteira de transação."""
import sqlite3
from contextlib import contextmanager

from flask import current_app, g


def connect(database_path):
    conn = sqlite3.connect(database_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_db():
    """Devolve a conexão da requisição atual, criando-a na primeira chamada."""
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE_PATH"])
    return g.db


def close_db(_exc=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_app(app):
    app.teardown_appcontext(close_db)


@contextmanager
def transaction(conn):
    """Unidade de trabalho: BEGIN IMMEDIATE, commit no sucesso e rollback em qualquer erro."""
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield conn
    except BaseException:
        conn.rollback()
        raise
    conn.commit()
