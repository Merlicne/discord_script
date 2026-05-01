import argparse

from discord import actions
from discord.client import fetch_guild_state
from discord.config import CSKKU_GRANT_CHANNELS
from discord.rules.base import handle_issues, run_rules
from discord.rules.guild import CommunityModeEnabled
from discord.rules.onboarding import OnboardingOptionHasChannels


def add_parser(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("fix-cohorts", help="Patch missing channel grants on existing onboarding options")
    p.add_argument("years", nargs="+", help="Cohort year labels to fix, e.g. 67 68")
    p.add_argument("--prompt-index", type=int, default=0, help="Onboarding prompt index (default 0)")
    p.add_argument("--auto-fix", action="store_true", help="Apply fixes automatically")
    p.set_defaults(func=run)


def run(args: argparse.Namespace) -> None:
    state = fetch_guild_state(args.token, args.guild_id)

    rules = [CommunityModeEnabled()] + [
        OnboardingOptionHasChannels(year, CSKKU_GRANT_CHANNELS, args.prompt_index)
        for year in args.years
    ]

    issues = run_rules(rules, state)
    handle_issues(issues, args.auto_fix, dry_run=args.dry_run)
    if args.dry_run:
        return

    actions.patch_onboarding_option_channels(
        args.token, args.guild_id, args.prompt_index, args.years, CSKKU_GRANT_CHANNELS
    )
