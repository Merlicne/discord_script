import argparse

from discord import actions
from discord.client import fetch_guild_state
from discord.config import (
    CSKKU_CATEGORY_UNIT,
    CSKKU_EVERYONE,
    CSKKU_TEACHER_ROLE,
    SEND,
    VIEW,
)
from discord.models import GuildState, Issue
from discord.rules.base import handle_issues, run_rules
from discord.rules.channel import ChannelHasRequiredOverwrites
from discord.rules.guild import CommunityModeEnabled


def add_parser(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser(
        "fix-channel-perms",
        help="Audit and fix permission overwrites on cohort channels",
    )
    p.add_argument("years", nargs="+", help="Cohort year labels, e.g. 67 68 69")
    p.add_argument("--auto-fix", action="store_true", help="Apply fixes automatically")
    p.set_defaults(func=run)


class _MissingRoleRule:
    def __init__(self, role_name: str):
        self.role_name = role_name

    def check(self, state: GuildState):
        yield Issue(
            level="block",
            message=f"Role '{self.role_name}' not found — cannot check channel permissions",
        )


def run(args: argparse.Namespace) -> None:
    state = fetch_guild_state(args.token, args.guild_id)

    rules: list = [CommunityModeEnabled()]
    for year in args.years:
        role_name = f"{year}'S STUDENT"
        year_role = state.find_role(role_name)
        if not year_role:
            rules.append(_MissingRoleRule(role_name))
            continue
        required_ows = {
            CSKKU_EVERYONE:        (0, VIEW | SEND),
            CSKKU_TEACHER_ROLE:    (VIEW | SEND, 0),
            year_role["id"]:       (VIEW | SEND, 0),
        }
        rules.append(
            ChannelHasRequiredOverwrites(f"{year}-student", CSKKU_CATEGORY_UNIT, required_ows, role_name)
        )

    issues = run_rules(rules, state)
    handle_issues(issues, args.auto_fix, dry_run=args.dry_run)
    if args.dry_run:
        return

    if args.auto_fix:
        for year in args.years:
            role_name = f"{year}'S STUDENT"
            year_role = state.find_role(role_name)
            if not year_role:
                continue
            ch = state.find_channel(f"{year}-student", CSKKU_CATEGORY_UNIT)
            if not ch:
                continue
            for role_id, (allow, deny) in {
                CSKKU_EVERYONE:     (0, VIEW | SEND),
                CSKKU_TEACHER_ROLE: (VIEW | SEND, 0),
                year_role["id"]:    (VIEW | SEND, 0),
            }.items():
                actions.apply_overwrite(args.token, ch["id"], role_id, allow, deny)
