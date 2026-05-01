from discord.client import api_get, api_patch, api_post, api_put, api_put_overwrite
from discord.config import VIEW, SEND, CSKKU_TEACHER_ROLE


def patch_role(token: str, guild_id: str, role_id: str, permissions: str) -> dict:
    role = api_patch(token, f"/guilds/{guild_id}/roles/{role_id}", {"permissions": permissions})
    print(f"[~] Role permissions patched: id={role_id} permissions={permissions}")
    return role


def create_role(token: str, guild_id: str, name: str, color: int) -> dict:
    role = api_post(token, f"/guilds/{guild_id}/roles", {
        "name": name, "color": color, "mentionable": True,
    })
    print(f"[+] Role created     : {role['name']} (id={role['id']})")
    return role


def create_cohort_channel(
    token: str,
    guild_id: str,
    name: str,
    year_role_id: str,
    everyone_id: str,
    category_id: str,
) -> dict:
    ch = api_post(token, f"/guilds/{guild_id}/channels", {
        "name": name,
        "type": 0,
        "parent_id": category_id,
        "permission_overwrites": [
            {"id": everyone_id,        "type": 0, "allow": "0",              "deny": str(VIEW | SEND)},
            {"id": CSKKU_TEACHER_ROLE, "type": 0, "allow": str(VIEW | SEND), "deny": "0"},
            {"id": year_role_id,       "type": 0, "allow": str(VIEW | SEND), "deny": "0"},
        ],
    })
    print(f"[+] Channel created  : #{ch['name']} (id={ch['id']})")
    return ch


def create_generic_channel(
    token: str,
    guild_id: str,
    name: str,
    role_id: str,
    everyone_id: str,
    category_id: str | None,
) -> dict:
    payload: dict = {
        "name": name,
        "type": 0,
        "permission_overwrites": [
            {"id": everyone_id, "type": 0, "allow": "0",              "deny": str(VIEW | SEND)},
            {"id": role_id,     "type": 0, "allow": str(VIEW | SEND), "deny": "0"},
        ],
    }
    if category_id:
        payload["parent_id"] = category_id
    ch = api_post(token, f"/guilds/{guild_id}/channels", payload)
    print(f"[+] Channel created  : #{ch['name']} (id={ch['id']})")
    return ch


def add_cohort_onboarding_option(
    token: str,
    guild_id: str,
    year: str,
    year_role_id: str,
    student_role_id: str,
    grant_channels: list[str],
    prompt_index: int,
) -> None:
    onboarding = api_get(token, f"/guilds/{guild_id}/onboarding")
    prompts    = onboarding.get("prompts", [])
    prompts[prompt_index]["options"].append({
        "title":       year,
        "description": "",
        "role_ids":    [student_role_id, year_role_id],
        "channel_ids": grant_channels,
        "emoji":       {"id": None, "name": "🎓", "animated": False},
    })
    api_put(token, f"/guilds/{guild_id}/onboarding", {
        "prompts":             prompts,
        "default_channel_ids": onboarding.get("default_channel_ids", []),
        "enabled":             True,
        "mode":                onboarding.get("mode", 0),
    })
    print(f"[+] Onboarding option '{year}' added -> roles=[student, {year}'S STUDENT]  channels={grant_channels}")


def patch_onboarding_option_channels(
    token: str,
    guild_id: str,
    prompt_index: int,
    cohort_titles: list[str],
    add_channels: list[str],
) -> int:
    onboarding = api_get(token, f"/guilds/{guild_id}/onboarding")
    prompts    = onboarding.get("prompts", [])
    target     = prompts[prompt_index]
    title_set  = set(cohort_titles)
    changed    = 0
    for opt in target.get("options", []):
        if opt["title"] in title_set:
            before = set(opt.get("channel_ids", []))
            after  = before | set(add_channels)
            if after != before:
                opt["channel_ids"] = list(after)
                changed += 1
                print(f"[~] Fixed '{opt['title']}' : added {sorted(after - before)}")
            else:
                print(f"[=] '{opt['title']}' : already has all channels, skip")
    if changed:
        api_put(token, f"/guilds/{guild_id}/onboarding", {
            "prompts":             prompts,
            "default_channel_ids": onboarding.get("default_channel_ids", []),
            "enabled":             True,
            "mode":                onboarding.get("mode", 0),
        })
    return changed


def upsert_onboarding_prompt(
    token: str,
    guild_id: str,
    role_id: str,
    channel_id: str,
    question: str,
    option_label: str,
    option_description: str,
) -> None:
    existing = api_get(token, f"/guilds/{guild_id}/onboarding")
    prompts  = existing.get("prompts", [])
    prompts.append({
        "type": 0,
        "title": question,
        "single_select": True,
        "required": True,
        "in_onboarding": True,
        "options": [{
            "title":       option_label,
            "description": option_description,
            "role_ids":    [role_id],
            "channel_ids": [channel_id],
            "emoji":       {"id": None, "name": "✅", "animated": False},
        }],
    })
    default_channels = existing.get("default_channel_ids", [])
    if channel_id not in default_channels:
        default_channels.append(channel_id)
    api_put(token, f"/guilds/{guild_id}/onboarding", {
        "prompts":             prompts,
        "default_channel_ids": default_channels,
        "enabled":             True,
        "mode":                existing.get("mode", 0),
    })
    print(f"[+] Onboarding prompt : \"{question}\"")
    print(f"    Option            : \"{option_label}\" -> grants role on select")


def wire_channel_to_prompt(
    token: str,
    guild_id: str,
    prompt_index: int,
    channel_id: str,
) -> int:
    onboarding = api_get(token, f"/guilds/{guild_id}/onboarding")
    prompts    = onboarding.get("prompts", [])
    target     = prompts[prompt_index]
    changed    = 0
    for opt in target.get("options", []):
        ids = set(opt.get("channel_ids", []))
        if channel_id not in ids:
            opt["channel_ids"] = list(ids | {channel_id})
            changed += 1
            print(f"[+] Wired {channel_id} -> option '{opt.get('title', '')}'")
    if changed:
        api_put(token, f"/guilds/{guild_id}/onboarding", {
            "prompts":             prompts,
            "default_channel_ids": onboarding.get("default_channel_ids", []),
            "enabled":             True,
            "mode":                onboarding.get("mode", 0),
        })
    return changed


def apply_overwrite(token: str, channel_id: str, role_id: str, allow: int, deny: int) -> None:
    api_put_overwrite(token, channel_id, role_id, allow, deny)
    print(f"[+] Overwrite applied : channel={channel_id} role={role_id} allow={allow} deny={deny}")
