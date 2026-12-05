# Feature: JSON-Formatted Help Output

## Overview
Add a `--help-json` option to Click commands that outputs the command's help
information as structured JSON instead of plain text.

## Requirements

1. **New decorator `help_json_option()`** in `click/decorators.py`:
   - Adds a `--help-json` flag to any command
   - When invoked, prints JSON to stdout and exits with code 0
   - The JSON must include: `name`, `help` (description), `params` (list of
     parameters with their `name`, `type`, `required`, `default`, `help` fields),
     and `subcommands` (list of subcommand names, if the command is a Group)

2. **Export** `help_json_option` from `click/__init__.py`

3. **JSON Structure**:
   ```json
   {
     "name": "mycli",
     "help": "My CLI tool description.",
     "params": [
       {
         "name": "name",
         "type": "STRING",
         "required": false,
         "default": "world",
         "help": "Your name."
       }
     ],
     "subcommands": []
   }
   ```

## Constraints
- Must not interfere with the existing --help flag
- JSON output must be valid, parseable JSON
- Must work with both commands and groups
