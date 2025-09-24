"""Persistence layer for member data."""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime
import sqlite3
from typing import Iterable, Iterator, Optional

from .models import Member


class MemberNotFoundError(LookupError):
    """Raised when a requested member cannot be found."""


class DuplicateEmailError(ValueError):
    """Raised when attempting to register a member with a duplicate email."""


class MemberRepository:
    """SQLite based repository that stores member data.

    The repository lazily initialises the underlying database and ensures
    the required schema exists. All rows are converted into :class:`Member`
    instances when returned to the caller.
    """

    def __init__(self, database_path: str = "members.db") -> None:
        self._database_path = database_path
        self._ensure_schema()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self._database_path)
        try:
            connection.row_factory = sqlite3.Row
            yield connection
            connection.commit()
        finally:
            connection.close()

    def _ensure_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS members (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    joined_at TEXT NOT NULL
                )
                """
            )

    def add_member(self, name: str, email: str) -> Member:
        """Persist a new member and return the created record."""
        joined_at = datetime.utcnow().isoformat(timespec="seconds")
        try:
            with self._connect() as conn:
                cursor = conn.execute(
                    "INSERT INTO members (name, email, joined_at) VALUES (?, ?, ?)",
                    (name, email, joined_at),
                )
                member_id = cursor.lastrowid
        except sqlite3.IntegrityError as exc:  # pragma: no cover - exercised via service
            if "UNIQUE" in str(exc).upper():
                raise DuplicateEmailError(f"Email '{email}' already registered") from exc
            raise
        return Member(member_id, name, email, datetime.fromisoformat(joined_at))

    def get_member(self, member_id: int) -> Member:
        """Return a member by ID or raise :class:`MemberNotFoundError`."""
        with self._connect() as conn:
            cursor = conn.execute(
                "SELECT id, name, email, joined_at FROM members WHERE id = ?",
                (member_id,),
            )
            row = cursor.fetchone()
        if row is None:
            raise MemberNotFoundError(f"Member with id {member_id} was not found")
        return Member.from_row(tuple(row))

    def iter_members(self) -> Iterable[Member]:
        """Yield all registered members ordered by creation date."""
        with self._connect() as conn:
            cursor = conn.execute(
                "SELECT id, name, email, joined_at FROM members ORDER BY joined_at ASC"
            )
            rows = cursor.fetchall()
        return [Member.from_row(tuple(row)) for row in rows]

    def update_member(
        self, member_id: int, *, name: Optional[str] = None, email: Optional[str] = None
    ) -> Member:
        """Update an existing member and return the updated record."""
        if name is None and email is None:
            return self.get_member(member_id)

        member = self.get_member(member_id)
        new_name = name if name is not None else member.name
        new_email = email if email is not None else member.email

        try:
            with self._connect() as conn:
                conn.execute(
                    "UPDATE members SET name = ?, email = ? WHERE id = ?",
                    (new_name, new_email, member_id),
                )
        except sqlite3.IntegrityError as exc:  # pragma: no cover - exercised via service
            if "UNIQUE" in str(exc).upper():
                raise DuplicateEmailError(f"Email '{new_email}' already registered") from exc
            raise
        return self.get_member(member_id)

    def delete_member(self, member_id: int) -> None:
        """Remove a member from the repository."""
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM members WHERE id = ?", (member_id,))
            if cursor.rowcount == 0:
                raise MemberNotFoundError(f"Member with id {member_id} was not found")

    def clear(self) -> None:
        """Delete all members. Useful for testing."""
        with self._connect() as conn:
            conn.execute("DELETE FROM members")
