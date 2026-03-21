"""PathMerge - Resolve YAML files with path-based merging and referencing.

This package provides functionality to resolve YAML configuration files with:
- Include directives for composing multiple files
- Reference resolution using JSONPath
- Merge operations on nested structures
"""

__version__ = "0.1.0"

from .core import resolve_file, Error

__all__ = ["__version__", "resolve_file", "Error"]
