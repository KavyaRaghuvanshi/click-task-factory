# Feature: `@click.count_option` Convenience Decorator

## Overview
Add a new convenience decorator `@click.count_option()` to Click that simplifies
the creation of counting options (e.g., verbosity flags like `-v`, `-vvv`).

## Requirements

1. **New decorator `count_option()`** in `click/decorators.py`:
   - Should accept `param_name` (default: `"verbose"`), which becomes the callback
     parameter name
   - Should accept `short` (default: `"-v"`), the short flag
   - Should accept `long` (default: auto-generated as `"--{param_name}"`), the long flag
   - Should accept `help` (default: `"Increase verbosity."`)
   - The option must use `count=True` and `default=0`
   - Must return a standard Click option decorator

2. **Export** `count_option` from `click/__init__.py`

3. **Behavior**:
   - `mycli -v` → count = 1
   - `mycli -vvv` → count = 3
   - `mycli --verbose --verbose` → count = 2
   - `mycli` (no flag) → count = 0
   - Custom names: `@click.count_option("debug", "-d")` should use `--debug`/`-d`

## Constraints
- Must not break any existing Click functionality
- Must follow Click's existing code style and patterns
- Must be compatible with Click's existing option system
