# CLAUDE.md

## Project

One-shot Discord CLI for CS KKU server. Python. No framework. Entry point: `discord_setup.py`.

## Commands

```bash
python discord_setup.py inspect
python discord_setup.py add-cohort <year> [--auto-fix] [--dry-run]
python discord_setup.py fix-cohorts <years...> [--auto-fix] [--dry-run]
python discord_setup.py fix-channel-perms <years...> [--auto-fix] [--dry-run]
python discord_setup.py setup --channel-name X [--category-id ID] [--role-id ID] [--prompt-index N]
```

## Architecture

Composable rules engine. Each command:
1. Fetches guild state (`fetch_guild_state`)
2. Runs rules (`run_rules`) → list of `Issue` objects
3. Calls `handle_issues` — exits on blocks, exits on warns unless `--auto-fix`
4. Executes actions (create/patch via Discord REST API)

## Key conventions

- Cohort channel name pattern: `{year}-student` (e.g. `#69-student`)
- Cohort channels live in `CSKKU_CATEGORY_UNIT` (STUDENT UNIT), not Text Channels
- Required channel overwrites: `@everyone` deny=3072, `TEACHER` allow=3072, `year_role` allow=3072
- `VIEW = 1 << 10 = 1024`, `SEND = 1 << 11 = 2048`, `VIEW|SEND = 3072`
- All server-specific IDs live in `discord/config.py` — never hardcode elsewhere
- `setup` command wires channel's parent category (not channel itself) to prompt options; skips if already covered
- `wire_channel_to_prompt` in `actions.py` adds a channel/category ID to ALL options of a given prompt index

## Adding a subcommand

1. Create `discord/commands/your_cmd.py` with `add_parser(sub)` and `run(args)`
2. Import and register in `discord_setup.py`

## Adding a rule

Create `discord/rules/your_rule.py` extending `Rule`, implement `check(state) -> Iterator[Issue]`. Import in the relevant command only.

## Issue levels

- `block` — always stops execution, cannot auto-fix
- `warn` — stops unless `--auto-fix`; should have a `fix` message
- `info` — printed only, never stops execution
