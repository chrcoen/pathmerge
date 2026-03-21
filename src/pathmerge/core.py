"""Core functionality for resolving and merging configuration files."""

import copy
from pathlib import Path
import jsonpath_ng.ext as jp
from typing import Any, Callable, List, Tuple


class Error(Exception):
    """Base class for exceptions in this module."""
    pass


class Resolver:
    """Resolves and merges YAML configuration files.

    Handles:
    - File inclusions via $include directive
    - JSONPath references using $ syntax
    - Recursive dictionary merging with $ref operations
    """

    def __init__(self,
                 load: Callable[[str], dict]):
        """Initialize the resolver.

        Args:
            load: Callable that loads a file by path and returns a dict
        """
        self.load = load
        self.root: dict | None = None
        self.wdir: Path | None = None
        self.include_stack: List[Tuple[dict, Path]] = []

    def resolve_file(self, file: str) -> dict:
        """Resolve a file and return the resolved data.

        Args:
            file: Path to the file to resolve

        Returns:
            dict: The resolved data

        Raises:
            Error: If resolution fails
        """
        path = Path(file)
        data = self.load(str(path))
        self.root = data
        self.wdir = path.parent
        return self._resolve_obj(self.root)

    def _resolve_obj(self, data: Any) -> Any:
        """Resolve any object recursively."""
        if isinstance(data, dict):
            return self._resolve_dict(data)
        elif isinstance(data, list):
            return [self._resolve_obj(item) for item in data]
        elif isinstance(data, str) and data.startswith('$'):
            return self._resolve_ref(data)
        else:
            return data

    def _resolve_ref(self, ref: str) -> Any:
        """Resolve a JSONPath reference and return the resolved object."""
        obj = self._find_one(ref, self.root)
        return copy.deepcopy(obj.value)

    def _resolve_dict(self, data: dict) -> dict:
        """Resolve a dictionary and return the resolved data."""
        # Process includes first
        new_data = {}
        for name, include_path in data.pop('$include', {}).items():
            if name in data:
                msg = (f"Include name '{name}' conflicts with "
                       f"existing key in the object: {data}")
                raise Error(msg)
            path = self.wdir / include_path
            new_data[name] = self._resolve_file_internal(path)

        # Prepare operations on object
        ops = data.pop('$ref', [])
        ops = [{'merge': ops}] if isinstance(ops, str) else ops
        self._expect(ops, list)
        merge_this = dict(merge='this')
        if merge_this not in ops:
            ops.append(merge_this)

        # Perform operations
        for op in ops:
            if op == merge_this:
                # Merge the current object itself into new created data
                for key in data:
                    val = self._merge(new_data.get(key, {}), data[key])
                    new_data[key] = val

                # Update to the original data to make sure the reference
                # can be resolved correctly
                data.clear()
                data.update(new_data)

                # Resolve all references
                for key in data:
                    data[key] = self._resolve_obj(data[key])

            elif 'merge' in op:
                # Merge the referenced object into the current object
                for ref in self._listify(op['merge']):
                    obj = self._resolve_ref(ref)
                    self._expect(obj, dict)
                    for k, v in obj.items():
                        val = self._merge(new_data.get(k, {}), v)
                        new_data[k] = val

            elif 'append' in op:
                # Append the referenced list to the current list
                self._expect(op['append'], list)
                path, *value = op['append']
                obj = self._find_one(path, new_data)
                self._expect(obj.value, list)
                obj.value.extend(value)

            elif 'prepend' in op:
                # Prepend the referenced list to the current list
                self._expect(op['prepend'], list)
                path, *value = op['prepend']
                obj = self._find_one(path, new_data)
                self._expect(obj.value, list)
                obj.value[0:0] = value

            elif 'delete' in op:
                # Delete the referenced item from the current object
                paths = self._listify(op['delete'])
                for path in paths:
                    obj = self._find_one(path, new_data)
                    parent = obj.context.value
                    if isinstance(parent, list):
                        key = obj.path.indices[0]
                    elif isinstance(parent, dict):
                        key = obj.path.fields[0]
                    else:
                        msg = "Unsupported parent type"
                        raise ValueError(msg)
                    del parent[key]

            else:
                raise ValueError(f"Unsupported operation: {op}")

        return data

    def _new_context(self, data: dict, wdir: Path):
        """Push the current root and wdir to the include stack."""
        self.include_stack.append((self.root, self.wdir))
        self.root = data
        self.wdir = wdir

    def _pop_context(self):
        """Pop the previous root and wdir from the include stack."""
        self.root, self.wdir = self.include_stack.pop()

    def _resolve_file_internal(self, file: Path) -> dict:
        """Resolve a file internally (preserving current root context)."""
        data = self.load(str(file))
        self._new_context(data, file.parent)
        result = self._resolve_obj(self.root)
        self._pop_context()
        return result

    @staticmethod
    def _listify(value) -> list:
        """Convert the value to a list if it is not already a list."""
        if isinstance(value, list):
            return value
        else:
            return [value]

    @staticmethod
    def _expect(obj: Any, typ: type) -> Any:
        """Assert that the object is of the expected type."""
        if not isinstance(obj, typ):
            raise Error(f"Expected object of type {typ}, got {type(obj)}")
        return obj

    @staticmethod
    def _merge(a: Any, b: Any) -> Any:
        """Merge two objects and return the merged result.

        The merge rules are:
        - If both objects are dicts, merge them recursively.
        - Otherwise, the second object overrides the first one.
        """
        if not isinstance(a, dict) or not isinstance(b, dict):
            return b
        result = a.copy()
        for key, value in b.items():
            if key in result:
                result[key] = Resolver._merge(result[key], value)
            else:
                result[key] = value
        return result

    @staticmethod
    def _find_one(path: str, data: Any) -> Any:
        """Find exactly one object matching the JSONPath."""
        obj = jp.parse(path).find(data)
        if len(obj) != 1:
            msg = (f"Expected exactly one match for {path}, "
                   f"got data={data}, matches={obj}")
            raise Error(msg)
        return obj[0]


def resolve_file(file: str,
                 load: Callable[[str], dict]) -> dict:
    """Resolve the file and return the resolved data.

    Args:
        file: Path to the file to resolve
        load: Callable that loads a file by path and returns a dict

    Returns:
        dict: The resolved data

    Raises:
        Error: If resolution fails
    """
    resolver = Resolver(load=load)
    return resolver.resolve_file(file)
