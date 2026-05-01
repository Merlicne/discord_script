from dataclasses import dataclass, field


@dataclass
class Issue:
    level: str    # "block" | "warn" | "info"
    message: str
    fix: str = ""


@dataclass
class GuildState:
    guild:      dict
    roles:      list[dict]
    channels:   list[dict]
    onboarding: dict | None = None

    def find_role(self, name: str) -> dict | None:
        return next((r for r in self.roles if r["name"] == name), None)

    def find_channel(self, name: str, category_id: str | None = None) -> dict | None:
        name_lower = name.lower()
        exact = None
        fallback = None
        for ch in self.channels:
            if ch["name"].lower() == name_lower:
                if category_id is None or ch.get("parent_id") == category_id:
                    exact = ch
                    break
                if fallback is None:
                    fallback = ch
        return exact or fallback

    def channels_in_category(self, category_id: str) -> list[dict]:
        return [ch for ch in self.channels if ch.get("parent_id") == category_id]
