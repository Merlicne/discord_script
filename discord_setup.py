#!/usr/bin/env python3
import argparse
import os
import sys

if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from dotenv import load_dotenv

from discord.commands import add_cohort, fix_channel_perms, fix_cohorts, inspect, setup

load_dotenv()


def main() -> None:
    parser = argparse.ArgumentParser(description="Discord one-shot setup CLI — CS KKU")
    parser.add_argument("--token",    default=os.getenv("DISCORD_TOKEN"),    help="Bot/user token")
    parser.add_argument("--guild-id", default=os.getenv("DISCORD_GUILD_ID"), help="Guild (server) ID")
    parser.add_argument("--dry-run",  action="store_true", help="Run preflight checks only, make no changes")

    sub = parser.add_subparsers(dest="command", required=True)
    inspect.add_parser(sub)
    add_cohort.add_parser(sub)
    fix_cohorts.add_parser(sub)
    fix_channel_perms.add_parser(sub)
    setup.add_parser(sub)

    args = parser.parse_args()

    if not args.token:
        print("error: --token or DISCORD_TOKEN env var required", file=sys.stderr)
        sys.exit(1)
    if not args.guild_id:
        print("error: --guild-id or DISCORD_GUILD_ID env var required", file=sys.stderr)
        sys.exit(1)

    args.func(args)


if __name__ == "__main__":
    main()
