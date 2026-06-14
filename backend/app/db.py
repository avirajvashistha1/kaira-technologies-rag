from typing import Dict, List, Optional

import psycopg2
from psycopg2.extras import RealDictCursor

from .config import settings

SOURCE_TABLE = "source_documents"


def fetch_documents() -> List[Dict]:
    with psycopg2.connect(settings.postgres_url) as connection:
        with connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                f"""
                SELECT id, title, content, source
                FROM {SOURCE_TABLE}
                ORDER BY id
                """
            )
            return cursor.fetchall()


def fetch_documents_page(limit: int, offset: int) -> List[Dict]:
    with psycopg2.connect(settings.postgres_url) as connection:
        with connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                f"""
                SELECT id, title, content, source, created_at
                FROM {SOURCE_TABLE}
                ORDER BY id DESC
                LIMIT %s OFFSET %s
                """,
                (limit, offset),
            )
            return cursor.fetchall()


def count_documents() -> int:
    with psycopg2.connect(settings.postgres_url) as connection:
        with connection.cursor() as cursor:
            cursor.execute(f"SELECT count(*) FROM {SOURCE_TABLE}")
            return cursor.fetchone()[0]


def insert_document(title: str, content: str, source: Optional[str]) -> Dict:
    with psycopg2.connect(settings.postgres_url) as connection:
        with connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                f"""
                INSERT INTO {SOURCE_TABLE} (title, content, source)
                VALUES (%s, %s, %s)
                RETURNING id, title, content, source, created_at
                """,
                (title, content, source),
            )
            document = cursor.fetchone()
            connection.commit()
            return document
