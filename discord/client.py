import sys
from typing import Any

import requests

from discord.config import BASE
from discord.models import GuildState


def auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bot {token}", "Content-Type": "application/json"}


def die(msg: str, resp: requests.Response | None = None) -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    if resp is not None:
        print(f"  Status : {resp.status_code}", file=sys.stderr)
        print(f"  Body   : {resp.text}", file=sys.stderr)
    sys.exit(1)


def api_get(token: str, path: str) -> Any:
    r = requests.get(f"{BASE}{path}", headers=auth_headers(token))
    if not r.ok:
        die(f"GET {path} failed", r)
    return r.json()


def api_post(token: str, path: str, payload: dict) -> Any:
    r = requests.post(f"{BASE}{path}", headers=auth_headers(token), json=payload)
    if not r.ok:
        die(f"POST {path} failed", r)
    return r.json()


def api_put(token: str, path: str, payload: dict) -> Any:
    r = requests.put(f"{BASE}{path}", headers=auth_headers(token), json=payload)
    if not r.ok:
        die(f"PUT {path} failed", r)
    return r.json()


def api_patch(token: str, path: str, payload: dict) -> Any:
    r = requests.patch(f"{BASE}{path}", headers=auth_headers(token), json=payload)
    if not r.ok:
        die(f"PATCH {path} failed", r)
    return r.json()


def api_put_overwrite(
    token: str,
    channel_id: str,
    role_id: str,
    allow_bits: int,
    deny_bits: int = 0,
) -> None:
    r = requests.put(
        f"{BASE}/channels/{channel_id}/permissions/{role_id}",
        headers=auth_headers(token),
        json={"type": 0, "allow": str(allow_bits), "deny": str(deny_bits)},
    )
    if not r.ok:
        die(f"PUT overwrite channel={channel_id} role={role_id} failed", r)


def fetch_guild_state(token: str, guild_id: str) -> GuildState:
    guild    = api_get(token, f"/guilds/{guild_id}")
    roles    = api_get(token, f"/guilds/{guild_id}/roles")
    channels = api_get(token, f"/guilds/{guild_id}/channels")
    try:
        onboarding = api_get(token, f"/guilds/{guild_id}/onboarding")
    except SystemExit:
        onboarding = None
    return GuildState(guild=guild, roles=roles, channels=channels, onboarding=onboarding)
