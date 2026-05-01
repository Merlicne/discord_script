import sys
from abc import ABC, abstractmethod
from collections.abc import Iterator

from discord.models import Issue, GuildState


class Rule(ABC):
    @abstractmethod
    def check(self, state: GuildState) -> Iterator[Issue]:
        ...


def run_rules(rules: list[Rule], state: GuildState) -> list[Issue]:
    issues: list[Issue] = []
    for rule in rules:
        issues.extend(rule.check(state))
    return issues


def handle_issues(issues: list[Issue], auto_fix: bool, dry_run: bool = False) -> None:
    blocks = [i for i in issues if i.level == "block"]
    warns  = [i for i in issues if i.level == "warn"]
    infos  = [i for i in issues if i.level == "info"]

    if dry_run:
        print("[dry-run] Preflight check only — no changes will be made.\n")

    if infos:
        print("[i] Informational (no action needed):")
        for i in infos:
            print(f"    {i.message}")
        print()

    if warns:
        if auto_fix and not dry_run:
            for i in warns:
                print(f"[auto-fix] {i.fix}")
        else:
            label = "[dry-run]" if dry_run else "[!] Preflight issues — use --auto-fix to resolve:"
            print(f"{label}\n")
            for i in warns:
                print(f"  WARN  : {i.message}")
                if i.fix:
                    print(f"  fix   : {i.fix}")

    if blocks:
        print("\n[!] Blocking issues (cannot auto-fix):\n")
        for i in blocks:
            print(f"  BLOCK : {i.message}")
        if not dry_run:
            sys.exit(1)

    if dry_run:
        return

    if warns and not auto_fix:
        sys.exit(1)
