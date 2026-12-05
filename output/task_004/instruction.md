# Feature: `required_if` Option Constraint

## Overview
Add support for conditional requirement constraints on Click options. An option
can be marked as required only when another option has a specific value.

## Requirements

1. **New `required_if` parameter** on `click.Option.__init__`:
   - Accepts a tuple of `(other_option_name, expected_value)`
   - When the other option equals the expected value, this option becomes required
   - When the other option has any other value, this option remains optional

2. **Validation**: The check runs during `Option.resolve_envvar_value` or via
   a callback/post-processing hook after all params are resolved.

3. **Implementation approach**: Override `Option.handle_parse_result` to check
   sibling option values via the context.

4. **Error message**: When the constraint is violated, raise `click.UsageError`
   with a clear message like:
   `"Error: --format is required when --output is 'file'."`

5. **Decorator support**: `@click.option("--format", required_if=("output", "file"))`

## Examples
```python
@click.command()
@click.option("--output", type=click.Choice(["stdout", "file"]), default="stdout")
@click.option("--format", required_if=("output", "file"))
def cli(output, format):
    ...
```
- `mycli --output stdout` → OK (--format not required)
- `mycli --output file --format csv` → OK
- `mycli --output file` → Error: --format is required when --output is 'file'.

## Constraints
- Must work with Click's existing option system
- Must not break any existing option behavior
- Must produce clear, helpful error messages
