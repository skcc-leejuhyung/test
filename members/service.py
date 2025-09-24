"""Business logic for the membership management system."""
from __future__ import annotations

import re
from typing import Iterable, Optional

from .models import Member
from .repository import DuplicateEmailError, MemberNotFoundError, MemberRepository

_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


class InvalidEmailError(ValueError):
    """Raised when an email does not match the expected pattern."""


class InvalidNameError(ValueError):
    """Raised when the provided name is empty or whitespace."""


class MemberService:
    """High level API for managing members."""

    def __init__(self, repository: Optional[MemberRepository] = None) -> None:
        self._repository = repository or MemberRepository()

    @staticmethod
    def _normalize_name(name: str) -> str:
        if not name or not name.strip():
            raise InvalidNameError("Name must not be empty")
        return name.strip()

    @staticmethod
    def _normalize_email(email: str) -> str:
        if not email or not email.strip():
            raise InvalidEmailError("Email must not be empty")
        normalized = email.strip().lower()
        if not _EMAIL_PATTERN.match(normalized):
            raise InvalidEmailError(f"Email '{email}' is not valid")
        return normalized

    def register_member(self, name: str, email: str) -> Member:
        """Register a new member after validating the input."""
        normalized_name = self._normalize_name(name)
        normalized_email = self._normalize_email(email)
        return self._repository.add_member(normalized_name, normalized_email)

    def get_member(self, member_id: int) -> Member:
        """Retrieve a single member by their identifier."""
        return self._repository.get_member(member_id)

    def list_members(self) -> Iterable[Member]:
        """Return an iterable of all registered members ordered by join date."""
        return self._repository.iter_members()

    def update_member(
        self, member_id: int, *, name: Optional[str] = None, email: Optional[str] = None
    ) -> Member:
        """Update an existing member with optional fields."""
        normalized_name = self._normalize_name(name) if name is not None else None
        normalized_email = self._normalize_email(email) if email is not None else None
        return self._repository.update_member(
            member_id, name=normalized_name, email=normalized_email
        )

    def delete_member(self, member_id: int) -> None:
        """Remove a member permanently."""
        self._repository.delete_member(member_id)


__all__ = [
    "MemberService",
    "Member",
    "MemberNotFoundError",
    "DuplicateEmailError",
    "InvalidEmailError",
    "InvalidNameError",
]
