from collections.abc import Iterator

from discord.models import Issue, GuildState
from discord.rules.base import Rule


class RoleNotExists(Rule):
    def __init__(self, name: str):
        self.name = name

    def check(self, state: GuildState) -> Iterator[Issue]:
        existing = state.find_role(self.name)
        if existing:
            yield Issue(
                level="warn",
                message=f"Role '{self.name}' already exists (id={existing['id']})",
                fix=f"Reuse existing role id={existing['id']} instead of creating",
            )


class RoleHasPermissions(Rule):
    def __init__(self, name: str, expected: str):
        self.name = name
        self.expected = expected

    def check(self, state: GuildState) -> Iterator[Issue]:
        role = state.find_role(self.name)
        if not role:
            return
        actual = role.get("permissions", "0")
        if actual != self.expected:
            yield Issue(
                level="warn",
                message=f"Role '{self.name}' has permissions={actual}, expected={self.expected}",
                fix=f"Patch role id={role['id']} permissions to {self.expected}",
            )
