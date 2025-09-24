from __future__ import annotations
import os
import sqlite3
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Post:
    id: int
    title: str
    author: str
    content: str
    created_at: str


class BoardStorage:
    """SQLite 기반으로 게시글을 저장하고 조회하는 간단한 저장소."""

    def __init__(self, database_path: str) -> None:
        self.database_path = database_path
        directory = os.path.dirname(database_path)
        if directory:
            os.makedirs(directory, exist_ok=True)
        self.initialise()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, detect_types=sqlite3.PARSE_DECLTYPES)
        connection.row_factory = sqlite3.Row
        return connection

    def initialise(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS posts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            connection.commit()

    def create_post(self, title: str, content: str, author: str = "") -> int:
        """새로운 게시글을 추가하고 생성된 ID를 반환한다."""
        title = title.strip()
        content = content.strip()
        author = author.strip() or "익명"

        if not title:
            raise ValueError("제목을 입력해주세요.")
        if not content:
            raise ValueError("내용을 입력해주세요.")

        with self._connect() as connection:
            cursor = connection.execute(
                "INSERT INTO posts (title, content, author) VALUES (?, ?, ?)",
                (title, content, author),
            )
            connection.commit()
            return int(cursor.lastrowid)

    def list_posts(self) -> List[Post]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT id, title, author, content, created_at FROM posts ORDER BY created_at DESC, id DESC"
            ).fetchall()
            return [Post(**dict(row)) for row in rows]

    def get_post(self, post_id: int) -> Optional[Post]:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT id, title, author, content, created_at FROM posts WHERE id = ?",
                (post_id,),
            ).fetchone()
            if row is None:
                return None
            return Post(**dict(row))

    def clear(self) -> None:
        with self._connect() as connection:
            connection.execute("DELETE FROM posts")
            connection.commit()
