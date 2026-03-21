# PathMerge

A Python package for resolving YAML configuration files with:
- **Include directives** - Compose multiple files together
- **Reference resolution** - Use JSONPath to reference values
- **Merge operations** - Recursively merge nested structures

## Installation

```bash
pip install -e .
```

For development with test dependencies:

```bash
pip install -e ".[dev]"
```

## Quick Start

### As a Library

```python
import yaml
import pathmerge

def load_yaml(path: str) -> dict:
    with open(path, 'r') as f:
        return yaml.safe_load(f)

# Resolve a configuration file
config = pathmerge.resolve_file('config.yaml', load_yaml)
```

### Command Line

```bash
# Resolve to stdout
pathmerge config.yaml

# Resolve to file
pathmerge config.yaml -o output.yaml
```

## Features

### 1. Include Directive - Compose Multiple Files

Combine configuration from multiple files:

```yaml
# config.yaml
$include:
  database: database.yaml
  cache: cache.yaml

application:
  name: MyApp
```

The included files' content becomes available in your configuration:
```yaml
database:
  host: localhost
  port: 5432
  
cache:
  type: redis
  host: localhost
  
application:
  name: MyApp
```

### 2. References - DRY Configuration

Use JSONPath syntax to reference values instead of repeating them:

```yaml
defaults:
  timeout: 30
  retries: 3

api:
  name: API Service
  timeout: $.defaults.timeout
  retries: $.defaults.retries

worker:
  name: Worker Service
  timeout: $.defaults.timeout
  retries: $.defaults.retries
```

Result after resolution:
```yaml
defaults:
  timeout: 30
  retries: 3

api:
  name: API Service
  timeout: 30
  retries: 3

worker:
  name: Worker Service
  timeout: 30
  retries: 3
```

### 3. Merge Operations - Template-Based Configuration

Use `$ref` to merge base templates into specific configurations:

```yaml
base_service:
  timeout: 30
  retries: 3
  debug: false
  
api_service:
  $ref: $.base_service
  name: API
  port: 8080
  timeout: 60  # Override base value

worker_service:
  $ref: $.base_service
  name: Worker
  port: 8081
  retries: 5  # Override base value
```

Result after resolution:
```yaml
base_service:
  timeout: 30
  retries: 3
  debug: false

api_service:
  timeout: 60
  retries: 3
  debug: false
  name: API
  port: 8080

worker_service:
  timeout: 30
  retries: 5
  debug: false
  name: Worker
  port: 8081
```

## Examples

The `examples/` directory contains complete demonstrations of each feature:

- **`01_simple.yaml`** - Basic YAML structure
- **`02_reference.yaml`** - Using JSONPath references
- **`03_include_*.yaml`** - Including multiple files
- **`04_merge.yaml`** - Merge operations with overrides
- **`05_comprehensive.yaml`** - All features combined

Try them out:

```bash
pathmerge examples/01_simple.yaml
pathmerge examples/02_reference.yaml
pathmerge examples/03_include_main.yaml
pathmerge examples/04_merge.yaml
pathmerge examples/05_comprehensive.yaml
```

See [examples/README.md](examples/README.md) for detailed explanations.

## Testing

Run tests with pytest:

```bash
pytest tests/ -v
```

Run with coverage:

```bash
pytest tests/ --cov=pathmerge --cov-report=html
```

## Project Structure

```
pathmerge/
├── src/pathmerge/           # Main package (src-layout)
│   ├── __init__.py         # Public API exports
│   ├── core.py             # Core resolution logic
│   └── __main__.py         # CLI entry point
├── tests/                   # Test suite
│   ├── __init__.py
│   ├── test_resolve.py    # Resolution tests
│   ├── testcases.yaml     # Test data
│   └── conftest.py        # Pytest configuration
├── examples/                # Feature demonstrations
│   ├── 01_simple.yaml
│   ├── 02_reference.yaml
│   ├── 03_include_*.yaml
│   ├── 04_merge.yaml
│   ├── 05_comprehensive.yaml
│   └── README.md          # Examples guide
├── pyproject.toml         # Project configuration
├── LICENSE                # MIT license
└── README.md              # This file
```

## API Reference

### `resolve_file(file: str, load: Callable) -> dict`

Resolve a configuration file and return the resolved data.

**Parameters:**
- `file`: Path to the file to resolve
- `load`: Callable that loads a file and returns a dict

**Returns:**
- dict: The resolved configuration data

**Raises:**
- `Error`: If resolution fails

### `Error`

Exception raised when resolution fails.

## License

MIT
