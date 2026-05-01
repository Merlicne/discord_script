from collections.abc import Iterator

from discord.models import Issue, GuildState
from discord.rules.base import Rule


class CommunityModeEnabled(Rule):
    def check(self, state: GuildState) -> Iterator[Issue]:
        if "COMMUNITY" not in state.guild.get("features", []):
            yield Issue(
                level="block",
                message="Guild not in Community mode — onboarding unavailable",
            )
