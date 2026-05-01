import argparse

from discord import actions
from discord.client import fetch_guild_state
from discord.config import (
    CSKKU_CATEGORY_UNIT,
    CSKKU_COHORT_COLOR,
    CSKKU_EVERYONE,
    CSKKU_GRANT_CHANNELS,
    CSKKU_STUDENT_ROLE,
    CSKKU_TEACHER_ROLE,
    SEND,
    VIEW,
)
from discord.rules.base import handle_issues, run_rules
from discord.rules.channel import ChannelHasRequiredOverwrites, ChannelNotExists
from discord.rules.guild import CommunityModeEnabled
from discord.rules.onboarding import OnboardingOptionNotExists
from discord.rules.role import RoleHasPermissions, RoleNotExists


def add_parser(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("add-cohort", help="Create a new year cohort role, channel, and onboarding option")
    p.add_argument("year", help="Cohort year label, e.g. 69")
    p.add_argument("--prompt-index", type=int, default=0, help="Onboarding prompt index (default 0)")
    p.add_argument("--auto-fix", action="store_true", help="Apply warn-level fixes automatically")
    p.set_defaults(func=run)


def run(args: argparse.Namespace) -> None:
    year      = args.year
    role_name = f"{year}'S STUDENT"
    ch_name   = f"{year}-student"

    state = fetch_guild_state(args.token, args.guild_id)

    year_role    = state.find_role(role_name)
    year_role_id = year_role["id"] if year_role else "__new__"

    template_perms = _find_template_permissions(state, year)

    required_ows = {
        CSKKU_EVERYONE:     (0, VIEW | SEND),
        CSKKU_TEACHER_ROLE: (VIEW | SEND, 0),
        year_role_id:       (VIEW | SEND, 0),
    }

    rules = [
        CommunityModeEnabled(),
        RoleNotExists(role_name),
        ChannelNotExists(ch_name, CSKKU_CATEGORY_UNIT),
        ChannelHasRequiredOverwrites(ch_name, CSKKU_CATEGORY_UNIT, required_ows, role_name),
        OnboardingOptionNotExists(year, args.prompt_index),
    ]
    if template_perms and year_role:
        rules.append(RoleHasPermissions(role_name, template_perms))

    issues = run_rules(rules, state)
    handle_issues(issues, args.auto_fix, dry_run=args.dry_run)
    if args.dry_run:
        return

    if not year_role:
        year_role    = actions.create_role(args.token, args.guild_id, role_name, CSKKU_COHORT_COLOR)
        year_role_id = year_role["id"]

    if template_perms and year_role.get("permissions") != template_perms:
        actions.patch_role(args.token, args.guild_id, year_role_id, template_perms)

    ch = state.find_channel(ch_name, CSKKU_CATEGORY_UNIT)
    if not ch:
        ch = actions.create_cohort_channel(
            args.token, args.guild_id, ch_name, year_role_id, CSKKU_EVERYONE, CSKKU_CATEGORY_UNIT
        )

    if not _onboarding_option_exists(state, year, args.prompt_index):
        grant_channels = list({*CSKKU_GRANT_CHANNELS, ch["id"]})
        actions.add_cohort_onboarding_option(
            args.token, args.guild_id, year, year_role_id, CSKKU_STUDENT_ROLE,
            grant_channels, args.prompt_index,
        )
    else:
        print(f"[=] Onboarding option '{year}' already exists, skip")


def _onboarding_option_exists(state, title: str, prompt_index: int) -> bool:
    if not state.onboarding:
        return False
    prompts = state.onboarding.get("prompts", [])
    if prompt_index >= len(prompts):
        return False
    return any(opt.get("title") == title for opt in prompts[prompt_index].get("options", []))


def _find_template_permissions(state, exclude_year: str) -> str | None:
    """Return permissions string from any existing year role, excluding the target year."""
    for role in state.roles:
        name = role.get("name", "")
        if name.endswith("'S STUDENT") and not name.startswith(f"{exclude_year}'S"):
            return role.get("permissions")
    return None
