import argparse

from discord.client import fetch_guild_state


def add_parser(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("inspect", help="Print current guild state (roles, channels, onboarding)")
    p.set_defaults(func=run)


def run(args: argparse.Namespace) -> None:
    state = fetch_guild_state(args.token, args.guild_id)

    print(f"\n=== Guild: {state.guild.get('name')} ===")
    print(f"Features: {state.guild.get('features', [])}\n")

    print("--- Roles ---")
    for r in state.roles:
        print(f"  {r['name']:30s}  id={r['id']}  color=#{r.get('color', 0):06X}  perms={r.get('permissions', '?')}")

    print("\n--- Channels ---")
    for ch in state.channels:
        ows = ch.get("permission_overwrites", [])
        ow_str = "  ".join(
            f"role={o['id']} allow={o.get('allow','0')} deny={o.get('deny','0')}"
            for o in ows
        )
        print(f"  #{ch['name']:35s}  id={ch['id']}  parent={ch.get('parent_id','-')}")
        if ows:
            print(f"    overwrites: {ow_str}")

    if state.onboarding:
        print("\n--- Onboarding Prompts ---")
        for i, prompt in enumerate(state.onboarding.get("prompts", [])):
            print(f"  [{i}] {prompt.get('title', '(no title)')}")
            for opt in prompt.get("options", []):
                print(
                    f"      option '{opt.get('title','')}'"
                    f"  roles={opt.get('role_ids',[])}  channels={opt.get('channel_ids',[])}"
                )
    print()
