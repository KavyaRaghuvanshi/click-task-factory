# Feature: Command Aliases for Click Groups

## Overview
Add first-class support for command aliases in Click so that a command can
be invoked by its primary name or any of its registered aliases.

## Requirements

1. **New `aliases` parameter on `click.Command.__init__`** in `click/core.py`:
   - Accepts `aliases: Optional[Sequence[str]] = None`
   - Stores `self.aliases: List[str] = list(aliases) if aliases else []`
   - Works with `@cli.command(aliases=["co", "chk"])` and `@cli.group(aliases=[...])`

2. **Alias resolution in `click.Group`**:
   - `Group.add_command(cmd, name=None)` registers all `cmd.aliases` in an
     internal mapping pointing to the primary command name.
   - `Group.get_command(ctx, cmd_name)` resolves both primary command names
     and registered aliases.
   - `Group.list_commands(ctx)` continues to return only primary command names
     (sorted), avoiding duplicate entries.

3. **Help output in `Group.format_commands`**:
   - Commands that have aliases should display them in the group help listing,
     e.g., `checkout (co, chk)`.

4. **Behavior**:
   - Invoking `mycli co` executes `checkout` with the exact same options/arguments.
   - `ctx.info_name` or help output still works cleanly.
   - Commands without aliases behave identically to before.

## Constraints
- Must be backward-compatible with all existing `Command` and `Group` behavior
- Must not break `list_commands()` or `to_info_dict()`
