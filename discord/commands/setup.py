import argparse

from discord import actions
from discord.client import fetch_guild_state
from discord.config import (
    CSKKU_EVERYONE,
    CSKKU_STUDENT_ROLE,
)
from discord.rules.base import handle_issues, run_rules
from discord.rules.channel import ChannelNotExists
from discord.rules.guild import CommunityModeEnabled


def add_parser(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("setup", help="Create a channel and wire it to an onboarding prompt")
    p.add_argument("--channel-name", required=True, help="Channel name to create")
    p.add_argument("--category-id", default=None, help="Parent category ID (optional)")
    p.add_argument("--role-id", default=CSKKU_STUDENT_ROLE, help="Role to allow VIEW+SEND (default: student)")
    p.add_argument("--prompt-index", type=int, default=1, help="Onboarding prompt index to wire to (default 1)")
    p.add_argument("--auto-fix", action="store_true", help="Apply warn-level fixes automatically")
    p.set_defaults(func=run)


def run(args: argparse.Namespace) -> None:
    state = fetch_guild_state(args.token, args.guild_id)

    rules = [
        CommunityModeEnabled(),
        ChannelNotExists(args.channel_name, args.category_id),
    ]

    issues = run_rules(rules, state)
    handle_issues(issues, args.auto_fix, dry_run=args.dry_run)
    if args.dry_run:
        return

    ch = state.find_channel(args.channel_name, args.category_id)
    if not ch:
        ch = actions.create_generic_channel(
            args.token, args.guild_id, args.channel_name,
            args.role_id, CSKKU_EVERYONE, args.category_id,
        )

    # prefer wiring the parent category; fall back to channel itself
    wire_id = ch.get("parent_id") or ch["id"]

    if _already_wired(state, wire_id, args.prompt_index):
        print(f"[=] {wire_id} already wired to all options in prompt {args.prompt_index} — skip")
        return

    count = actions.wire_channel_to_prompt(args.token, args.guild_id, args.prompt_index, wire_id)
    if not count:
        print(f"[=] Nothing to wire — prompt {args.prompt_index} has no options yet")


def _already_wired(state, channel_id: str, prompt_index: int) -> bool:
    if not state.onboarding:
        return False
    prompts = state.onboarding.get("prompts", [])
    if prompt_index >= len(prompts):
        return False
    options = prompts[prompt_index].get("options", [])
    return bool(options) and all(channel_id in opt.get("channel_ids", []) for opt in options)
