"""Baza ulanishi: DATABASE_URL bo'lsa Supabase (PostgreSQL), bo'lmasa mahalliy SQLite (data.db).

Kodda so'rovlar bir xil yoziladi: o'rinbosar belgisi '?', qator esa r["ustun"] yoki r[0] ko'rinishida o'qiladi.
"""
import sqlite3, threading

_pool = None
_lock = threading.Lock()


class Row(dict):
    """sqlite3.Row ga o'xshash qator: nom yoki tartib raqami bilan o'qiladi."""
    def __getitem__(self, key):
        if isinstance(key, int):
            return list(self.values())[key]
        return super().__getitem__(key)


def _row_factory(cursor):
    names = [col.name for col in cursor.description] if cursor.description else []
    return lambda values: Row(zip(names, values))


def _get_pool(url):
    global _pool
    with _lock:
        if _pool is None:
            from psycopg_pool import ConnectionPool
            _pool = ConnectionPool(
                url, min_size=1, max_size=8, timeout=30, max_idle=300, open=True,
                check=ConnectionPool.check_connection,  # uzilgan ulanishni avtomatik almashtiradi
                # prepare_threshold=None — Supabase pooler bilan mos ishlashi uchun
                kwargs={"autocommit": True, "row_factory": _row_factory, "prepare_threshold": None},
            )
    return _pool


class PgConn:
    def __init__(self, url):
        self._pool = _get_pool(url)
        self._conn = self._pool.getconn()

    def execute(self, sql, params=None):
        return self._conn.execute(sql.replace("?", "%s"), params)

    def commit(self):
        pass  # autocommit

    def close(self):
        if self._conn is not None:
            conn, self._conn = self._conn, None
            self._pool.putconn(conn)

    def __del__(self):  # xatolik bo'lib close() chaqirilmasa ham ulanish pulga qaytadi
        try:
            self.close()
        except Exception:
            pass


def connect(database_url, sqlite_path):
    if database_url:
        return PgConn(database_url)
    c = sqlite3.connect(sqlite_path, timeout=30)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c
