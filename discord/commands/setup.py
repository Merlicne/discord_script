import argparse

from discord import actions
from discord.client import fetch_guild_state
from discord.config import (
    CSKKU_CATEGORY_UNIT,
    CSKKU_EVERYONE,
    CSKKU_STUDENT_ROLE,
)
from discord.rules.base import handle_issues, run_rules
from discord.rules.channel import ChannelNotExists
from discord.rules.guild import CommunityModeEnabled


def add_parser(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("setup", help="One-shot guild setup: create student channel and onboarding prompt")
    p.add_argument("--channel-name", required=True, help="Channel name to create")
    p.add_argument("--question", required=True, help="Onboarding prompt question text")
    p.add_argument("--option-label", required=True, help="Onboarding option label")
    p.add_argument("--option-description", default="", help="Onboarding option description")
    p.add_argument("--auto-fix", action="store_true", help="Apply warn-level fixes automatically")
    p.set_defaults(func=run)


def run(args: argparse.Namespace) -> None:
    state = fetch_guild_state(args.token, args.guild_id)

    rules = [
        CommunityModeEnabled(),
        ChannelNotExists(args.channel_name, CSKKU_CATEGORY_UNIT),
    ]

    issues = run_rules(rules, state)
    handle_issues(issues, args.auto_fix, dry_run=args.dry_run)
    if args.dry_run:
        return

    ch = state.find_channel(args.channel_name, CSKKU_CATEGORY_UNIT)
    if not ch:
        ch = actions.create_generic_channel(
            args.token, args.guild_id, args.channel_name,
            CSKKU_STUDENT_ROLE, CSKKU_EVERYONE, CSKKU_CATEGORY_UNIT,
        )

    actions.upsert_onboarding_prompt(
        args.token, args.guild_id,
        CSKKU_STUDENT_ROLE, ch["id"],
        args.question, args.option_label, args.option_description,
    )
