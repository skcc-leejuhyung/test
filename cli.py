"""Simple command line interface for the membership service."""
from __future__ import annotations

import argparse
from typing import Iterable

from members.service import (
    DuplicateEmailError,
    InvalidEmailError,
    InvalidNameError,
    Member,
    MemberNotFoundError,
    MemberService,
)


def _format_member(member: Member) -> str:
    return (
        f"[{member.id}] {member.name} <{member.email}> registered at "
        f"{member.joined_at.isoformat(sep=' ', timespec='seconds')}"
    )


def _print_members(members: Iterable[Member]) -> None:
    found = False
    for member in members:
        print(_format_member(member))
        found = True
    if not found:
        print("No members registered yet.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Simple membership manager")
    subparsers = parser.add_subparsers(dest="command", required=True)

    register_parser = subparsers.add_parser("add", help="Register a new member")
    register_parser.add_argument("name", help="Name of the member")
    register_parser.add_argument("email", help="Unique email address for the member")

    list_parser = subparsers.add_parser("list", help="List all members")
    list_parser.set_defaults(limit=None)

    get_parser = subparsers.add_parser("get", help="Get details of a single member")
    get_parser.add_argument("member_id", type=int)

    update_parser = subparsers.add_parser("update", help="Update an existing member")
    update_parser.add_argument("member_id", type=int)
    update_parser.add_argument("--name", help="New name")
    update_parser.add_argument("--email", help="New email")

    delete_parser = subparsers.add_parser("delete", help="Delete a member")
    delete_parser.add_argument("member_id", type=int)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    service = MemberService()

    try:
        if args.command == "add":
            member = service.register_member(args.name, args.email)
            print("Member registered:")
            print(_format_member(member))
        elif args.command == "list":
            _print_members(service.list_members())
        elif args.command == "get":
            member = service.get_member(args.member_id)
            print(_format_member(member))
        elif args.command == "update":
            member = service.update_member(args.member_id, name=args.name, email=args.email)
            print("Member updated:")
            print(_format_member(member))
        elif args.command == "delete":
            service.delete_member(args.member_id)
            print(f"Member {args.member_id} deleted")
    except (InvalidEmailError, InvalidNameError, DuplicateEmailError) as exc:
        parser.error(str(exc))
    except MemberNotFoundError as exc:
        parser.error(str(exc))


if __name__ == "__main__":  # pragma: no cover - CLI entry point
    main()
