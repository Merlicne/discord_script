# discord-script

One-shot Discord CLI for CS KKU server management. Creates cohort roles, channels, and onboarding options via the Discord REST API.

## Setup

```bash
pip install requests python-dotenv
cp .env.example .env
# fill in .env
```

## Configuration

```env
DISCORD_TOKEN=your_bot_or_user_token_here
DISCORD_GUILD_ID=your_guild_id_here
```

## Usage

All commands accept `--dry-run` (check only, no changes). Most accept `--auto-fix` (apply warn-level fixes automatically).

### Inspect guild state
```bash
python discord_setup.py inspect
```

### Add a new cohort year
```bash
python discord_setup.py add-cohort 70
python discord_setup.py --dry-run add-cohort 70
python discord_setup.py add-cohort 70 --auto-fix
```

Creates: role `70'S STUDENT`, channel `#70-student` in STUDENT UNIT, onboarding option `70` in prompt 0.

### Fix missing channel grants on onboarding options
```bash
python discord_setup.py fix-cohorts 67 68 --auto-fix
```

### Fix channel permission overwrites
```bash
python discord_setup.py fix-channel-perms 62 63 64 65 66 67 68 --auto-fix
```

Required overwrites per cohort channel:
- `@everyone` deny VIEW+SEND
- `TEACHER` allow VIEW+SEND
- `{year}'S STUDENT` allow VIEW+SEND

### Create a channel and wire to onboarding prompt
```bash
# create channel in a category, wire category to prompt[1] (second question)
python discord_setup.py setup \
  --channel-name my-channel \
  --category-id 1241418909522071594

# no category — wires the channel itself
python discord_setup.py setup --channel-name my-channel
```

If the channel's parent category is already in all options of the target prompt, wiring is skipped automatically.

Options:
- `--category-id` — parent category ID (optional)
- `--role-id` — role to allow VIEW+SEND (default: student role)
- `--prompt-index` — onboarding prompt to wire to (default: 1)

## Project structure

```
discord_setup.py          # entry point
discord/
  config.py               # server-specific constants (IDs, permission bits)
  models.py               # Issue, GuildState dataclasses
  client.py               # HTTP helpers + fetch_guild_state
  actions.py              # all write operations (create/patch/put)
  rules/                  # composable preflight rules
    base.py               # Rule ABC, run_rules, handle_issues
    guild.py              # CommunityModeEnabled
    role.py               # RoleNotExists, RoleHasPermissions
    channel.py            # ChannelNotExists, ChannelHasRequiredOverwrites
    onboarding.py         # OnboardingOptionNotExists, OnboardingOptionHasChannels, ChannelWiredToPrompt
  commands/               # one module per subcommand
    inspect.py
    add_cohort.py
    fix_cohorts.py
    fix_channel_perms.py
    setup.py
```

## Adding a new rule

Create a class in `discord/rules/` extending `Rule`, implement `check(state) -> Iterator[Issue]`, import in the relevant command. No other files change.
