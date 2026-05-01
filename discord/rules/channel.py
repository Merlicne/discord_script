from collections.abc import Iterator

from discord.config import CSKKU_EVERYONE, CSKKU_TEACHER_ROLE, CSKKU_STUDENT_ROLE
from discord.models import Issue, GuildState
from discord.rules.base import Rule

_KNOWN_ROLES = {
    CSKKU_EVERYONE:     "@everyone",
    CSKKU_TEACHER_ROLE: "Teacher",
    CSKKU_STUDENT_ROLE: "Student",
}


def _role_label(role_id: str, fallback: str = "") -> str:
    return _KNOWN_ROLES.get(role_id, fallback or f"role:{role_id}")


class ChannelNotExists(Rule):
    def __init__(self, name: str, category_id: str | None = None):
        self.name = name
        self.category_id = category_id

    def check(self, state: GuildState) -> Iterator[Issue]:
        existing = state.find_channel(self.name, self.category_id)
        if existing:
            yield Issue(
                level="warn",
                message=f"Channel '#{self.name}' already exists (id={existing['id']})",
                fix=f"Reuse existing channel id={existing['id']} instead of creating",
            )


class ChannelHasRequiredOverwrites(Rule):
    """
    required: dict mapping role_id -> (allow_bits, deny_bits)
    Any overwrite NOT in required is reported as info (not auto-fixed).
    Missing or wrong required overwrite is reported as warn (auto-fixable).
    """

    def __init__(
        self,
        channel_name: str,
        category_id: str | None,
        required: dict[str, tuple[int, int]],
        year_role_label: str = "",
    ):
        self.channel_name = channel_name
        self.category_id = category_id
        self.required = required
        self.year_role_label = year_role_label

    def check(self, state: GuildState) -> Iterator[Issue]:
        ch = state.find_channel(self.channel_name, self.category_id)
        if not ch:
            return

        existing: dict[str, dict] = {
            ow["id"]: ow for ow in ch.get("permission_overwrites", [])
        }

        for role_id, (want_allow, want_deny) in self.required.items():
            label = _role_label(role_id, self.year_role_label if role_id not in _KNOWN_ROLES else "")
            ow = existing.get(role_id)
            if ow is None:
                yield Issue(
                    level="warn",
                    message=f"#{self.channel_name}: missing required overwrite for {label}",
                    fix=f"Add overwrite channel={ch['id']} role={role_id} allow={want_allow} deny={want_deny}",
                )
            else:
                actual_allow = int(ow.get("allow", "0"))
                actual_deny  = int(ow.get("deny",  "0"))
                if actual_allow != want_allow or actual_deny != want_deny:
                    yield Issue(
                        level="warn",
                        message=(
                            f"#{self.channel_name}: wrong overwrite for {label} "
                            f"(allow={actual_allow} deny={actual_deny}, "
                            f"want allow={want_allow} deny={want_deny})"
                        ),
                        fix=f"Patch overwrite channel={ch['id']} role={role_id} allow={want_allow} deny={want_deny}",
                    )

        for role_id, ow in existing.items():
            if role_id not in self.required:
                label = _role_label(role_id)
                yield Issue(
                    level="info",
                    message=(
                        f"#{self.channel_name}: extra overwrite for {label} "
                        f"(allow={ow.get('allow','0')} deny={ow.get('deny','0')}) — not auto-fixed"
                    ),
                )
