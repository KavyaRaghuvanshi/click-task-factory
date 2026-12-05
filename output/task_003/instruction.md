# Feature: `Duration` Parameter Type

## Overview
Add a new `DurationParamType` (exposed as `click.Duration` and `click.DURATION`)
that parses human-readable duration strings into total seconds.

## Requirements

1. **New class `DurationParamType`** in `click/types.py`:
   - `name = "DURATION"`
   - Parses strings with optional unit suffixes: `d` (days=86400s), `h` (hours=3600s),
     `m` (minutes=60s), `s` (seconds=1)
   - Multiple units can be combined: `"1h30m"` → 5400
   - Plain integers are treated as seconds: `"120"` → 120
   - Invalid formats should raise `click.BadParameter`
   - The converted value is always an `int` (total seconds)

2. **Convenience instances**: `Duration = DurationParamType()` and `DURATION = Duration`

3. **Export** `Duration` and `DURATION` from `click/__init__.py`

4. **Supported formats**:
   - `"30s"` → 30
   - `"5m"` → 300
   - `"2h"` → 7200
   - `"1d"` → 86400
   - `"1h30m"` → 5400
   - `"1d12h30m15s"` → 131415
   - `"120"` → 120 (plain integer = seconds)

## Constraints
- Must follow Click's ParamType interface
- Must produce clear error messages for invalid input
- Must work with @click.option and @click.argument
