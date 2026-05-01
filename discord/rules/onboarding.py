from collections.abc import Iterator

from discord.models import Issue, GuildState
from discord.rules.base import Rule


class OnboardingOptionNotExists(Rule):
    """Warns if a cohort onboarding option (by title) already exists."""

    def __init__(self, title: str, prompt_index: int = 0):
        self.title = title
        self.prompt_index = prompt_index

    def check(self, state: GuildState) -> Iterator[Issue]:
        if not state.onboarding:
            return
        prompts = state.onboarding.get("prompts", [])
        if self.prompt_index >= len(prompts):
            return
        for opt in prompts[self.prompt_index].get("options", []):
            if opt.get("title") == self.title:
                yield Issue(
                    level="warn",
                    message=f"Onboarding option '{self.title}' already exists in prompt {self.prompt_index}",
                    fix=f"Skip adding duplicate option '{self.title}'",
                )
                return


class OnboardingOptionHasChannels(Rule):
    """Warns if a cohort onboarding option is missing required channel grants."""

    def __init__(self, title: str, required_channel_ids: list[str], prompt_index: int = 0):
        self.title = title
        self.required_channel_ids = required_channel_ids
        self.prompt_index = prompt_index

    def check(self, state: GuildState) -> Iterator[Issue]:
        if not state.onboarding:
            return
        prompts = state.onboarding.get("prompts", [])
        if self.prompt_index >= len(prompts):
            return
        for opt in prompts[self.prompt_index].get("options", []):
            if opt.get("title") != self.title:
                continue
            have = set(opt.get("channel_ids", []))
            missing = [c for c in self.required_channel_ids if c not in have]
            if missing:
                yield Issue(
                    level="warn",
                    message=f"Onboarding option '{self.title}' missing channel grants: {missing}",
                    fix=f"Add channels {missing} to option '{self.title}'",
                )
            return
