# PathMerge Examples

This directory contains example YAML files demonstrating the key features of PathMerge.

## Examples Overview

### 1. Simple YAML (`01_simple.yaml`)
**Concept:** Basic YAML structure with no special features

A straightforward configuration file without any references or includes. This shows what a normal YAML file looks like before using PathMerge features.

```bash
pathmerge examples/01_simple.yaml
```

---

### 2. References (`02_reference.yaml`)
**Concept:** Using JSONPath to reference other values

Demonstrates how to use `$` references to avoid duplication. Values starting with `$` are resolved using JSONPath syntax, allowing you to reference any part of the configuration.

```bash
pathmerge examples/02_reference.yaml
```

**Features:**
- Define values once in `defaults`
- Reference them from multiple places using JSONPath (`$.defaults.timeout`)
- Changes to the source value automatically apply everywhere

---

### 3. Includes (`03_include_*.yaml`)
**Concept:** Including configuration from other files

Shows how to split configuration across multiple files for better organization. The main file includes database and cache configuration from separate files.

```bash
pathmerge examples/03_include_main.yaml
```

**Features:**
- Use `$include` section to specify included files
- Each include gets a key name (e.g., `database`, `cache`)
- Included content becomes a nested object in the result

**Files:**
- `03_include_main.yaml` - Main configuration with includes
- `03_include_database.yaml` - Database configuration
- `03_include_cache.yaml` - Cache configuration

---

### 4. Merge Operations (`04_merge.yaml`)
**Concept:** Merging base templates into specific configurations

Demonstrates using `$ref` to merge a base template into multiple service configurations, with ability to override specific values.

```bash
pathmerge examples/04_merge.yaml
```

**Features:**
- Define a `base` template with common settings
- Use `$ref: $.base` to merge the template
- Override specific values in each service
- Base values are recursively merged, allowing selective overrides

---

### 5. Comprehensive (`05_comprehensive.yaml`)
**Concept:** All features combined

The complete example showing how to use includes, references, and merge operations together in a realistic application configuration.

```bash
pathmerge examples/05_comprehensive.yaml
```

**Features Demonstrated:**
1. **Includes** - Loads security configuration from a separate file
2. **References** - Reuses default values throughout the config
3. **Merge** - Applies service template to all services
4. **Nested References** - References included content (`$.security.db_password`)
5. **Override** - Services override template values with their specific settings

**Files:**
- `05_comprehensive.yaml` - Main configuration
- `05_comprehensive_security.yaml` - Security settings (included)

**Result Structure:**
```yaml
application:
  name: ComprehensiveApp
  version: 2.0.0
  
services:
  api:
    timeout: 60  # Overridden
    port: 8080
    # ... merged from template
    
  worker:
    timeout: 120  # Different override
    port: 8081
    # ... merged from template
    
database:
  password: secure_db_password  # From included security.yaml
  timeout: 30  # From defaults
```

---

## Quick Start

Try each example:

```bash
# Example 1: Simple structure
pathmerge examples/01_simple.yaml

# Example 2: References  
pathmerge examples/02_reference.yaml

# Example 3: Includes
pathmerge examples/03_include_main.yaml

# Example 4: Merge operations
pathmerge examples/04_merge.yaml

# Example 5: Everything together
pathmerge examples/05_comprehensive.yaml

# Save output to file
pathmerge examples/05_comprehensive.yaml -o output.yaml
```

## Key Concepts

### References (`$`)
Any value starting with `$` is treated as a JSONPath reference:
```yaml
source:
  value: 42
  
target: $.source.value  # Will be resolved to 42
```

### Includes (`$include`)
The `$include` section lets you compose multiple files:
```yaml
$include:
  database: database.yaml
  cache: cache.yaml
```

### Merge (`$ref`)
Use `$ref` to merge base configuration:
```yaml
base:
  timeout: 30
  retries: 3
  
service:
  $ref: $.base  # Merges base
  port: 8080    # Overrides or adds new values
```

## Use Cases

- **Shared Configuration** - Use includes to separate concerns (database, security, etc.)
- **DRY Principle** - Use references to avoid repeating values
- **Configuration Templates** - Use merge to create variants from base templates
- **Multi-Environment** - Combine includes and references for dev/staging/prod configs
- **Large Configurations** - Use includes to keep files manageable

## Advanced Patterns

### Pattern 1: Defaults + Overrides
```yaml
defaults:
  timeout: 30
  
service:
  $ref: $.defaults
  timeout: 60  # Override just this value
```

### Pattern 2: Shared Base + Environment Overrides
```yaml
$include:
  env: env-production.yaml

base_config:
  # ... common settings
  
production:
  $ref: $.base_config
  # ... merge with env-specific overrides
```

### Pattern 3: Complex Nesting
```yaml
defaults: &defaults
  logging:
    level: INFO
    
services:
  api:
    timeout: $.defaults.timeout
    logging: $.defaults.logging
```

---

For more information, see the main [README.md](../README.md)
