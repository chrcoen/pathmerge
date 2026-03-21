#!/usr/bin/env python
"""PathMerge - Command-line tool for resolving YAML configurations.

Resolves YAML files with includes, references, and merge operations.
"""

import argparse
import sys
import yaml
import pathmerge


def load_yaml(file: str) -> dict:
    """Load a YAML file."""
    with open(file, 'r') as f:
        return yaml.safe_load(f)


def save_yaml(data: dict, file: str) -> None:
    """Save data to a YAML file."""
    with open(file, 'w') as f:
        yaml.dump(data, f, default_flow_style=False, sort_keys=False)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Resolve YAML files with path-based merging '
                    'and referencing',
        epilog='Example: pathmerge input.yaml -o output.yaml'
    )
    parser.add_argument(
        'input',
        help='Input YAML file to resolve'
    )
    parser.add_argument(
        '-o', '--output',
        help='Output file (default: print to stdout)',
        default=None
    )

    args = parser.parse_args()

    try:
        # Resolve the file
        resolved = pathmerge.resolve_file(args.input, load_yaml)

        # Write output
        if args.output:
            save_yaml(resolved, args.output)
            print(f"✓ Output written to {args.output}", file=sys.stderr)
        else:
            # Print to stdout
            print(yaml.dump(resolved, default_flow_style=False))

    except pathmerge.Error as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except FileNotFoundError as e:
        print(f"File not found: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
