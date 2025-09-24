from __future__ import annotations

from pathlib import Path

import pytest

from members.repository import DuplicateEmailError, MemberNotFoundError, MemberRepository
from members.service import InvalidEmailError, InvalidNameError, MemberService


@pytest.fixture()
def repo(tmp_path: Path) -> MemberRepository:
    db_path = tmp_path / "members.db"
    return MemberRepository(str(db_path))


@pytest.fixture()
def service(repo: MemberRepository) -> MemberService:
    return MemberService(repo)


def test_register_and_list_members(service: MemberService) -> None:
    member = service.register_member("홍길동", "hong@example.com")
    members = list(service.list_members())
    assert members == [member]
    assert member.id == 1
    assert member.name == "홍길동"
    assert member.email == "hong@example.com"


def test_register_rejects_duplicate_email(service: MemberService) -> None:
    service.register_member("홍길동", "hong@example.com")
    with pytest.raises(DuplicateEmailError):
        service.register_member("임꺽정", "hong@example.com")


def test_register_rejects_invalid_email(service: MemberService) -> None:
    with pytest.raises(InvalidEmailError):
        service.register_member("홍길동", "not-an-email")


def test_register_rejects_blank_name(service: MemberService) -> None:
    with pytest.raises(InvalidNameError):
        service.register_member("   ", "hong@example.com")


def test_update_member(service: MemberService) -> None:
    member = service.register_member("홍길동", "hong@example.com")
    updated = service.update_member(member.id, name="임꺽정", email="lim@example.com")
    assert updated.id == member.id
    assert updated.name == "임꺽정"
    assert updated.email == "lim@example.com"


def test_update_member_with_duplicate_email(service: MemberService) -> None:
    first = service.register_member("홍길동", "hong@example.com")
    second = service.register_member("임꺽정", "lim@example.com")
    with pytest.raises(DuplicateEmailError):
        service.update_member(first.id, email=second.email)


def test_delete_member(service: MemberService) -> None:
    member = service.register_member("홍길동", "hong@example.com")
    service.delete_member(member.id)
    with pytest.raises(MemberNotFoundError):
        service.get_member(member.id)


def test_delete_missing_member_raises(service: MemberService) -> None:
    with pytest.raises(MemberNotFoundError):
        service.delete_member(123)


def test_get_missing_member_raises(service: MemberService) -> None:
    with pytest.raises(MemberNotFoundError):
        service.get_member(321)
