# Amazon Interview Prep · 12 Recursive Schema Validation

[Related practice and self-checks](../study/01-algorithms.md#parsing-validation-and-segmentation)

**RE / MLE · Hard · Live coding.** Based on an interview report dated 2026-03-21. Agree on the interface first. The input is an already parsed JSON tree, a schema is compiled once and reused, and validation returns a list of errors. An empty list means the input passed.

## Supported Rules

- **Objects.** `properties` assigns schemas to declared fields, and `required` checks only for the presence of a key. `additionalProperties` is a boolean switch that allows extra fields by default. A required field can be `null` if its type allows it.
- **Arrays and primitive types.** `items` can assign one schema to all elements. The validator also supports `minItems` and `maxItems`. The primitive types are strings, booleans, integers, numbers, and `null`. The `integer` type accepts `2.0` because the fractional part is zero. Booleans are validated separately from numbers, and the string `"2"` is accepted only as a string.
- **Nullable values and error paths.** Use a type array such as `"type": ["string", "null"]` to declare a nullable type. Return errors as `(JSON Pointer, message)` pairs. The root path is the empty string, and `~` and `/` within keys are escaped as `~0` and `~1`, in that order. For a missing required key, report the path where it should appear. [Draft-07 Validation](https://json-schema.org/draft-07/draft-handrews-json-schema-validation-01) · [RFC 6901](https://www.rfc-editor.org/rfc/rfc6901#section-3)

## Implementation

This exercise requires an explicit `type` at every node. A type array can contain exactly one non-null type and `null`. The compiler builds the corresponding validator for each type. Each validator handles its own rules, and all validators append to a shared list of errors.

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass
from math import isfinite


def child_path(path, key):
    token = str(key).replace("~", "~0").replace("/", "~1")
    return f"{path}/{token}"


@dataclass(frozen=True)
class Schema(ABC):
    nullable: bool

    def validate(self, data, path=""):
        errors = []
        self.collect(data, path, errors)
        return errors

    def collect(self, data, path, errors):
        if data is not None or not self.nullable:
            self.check(data, path, errors)

    @abstractmethod
    def check(self, data, path, errors):
        raise NotImplementedError


PRIMITIVE_TYPES = {"string": str, "boolean": bool, "null": type(None)}


@dataclass(frozen=True)
class PrimitiveSchema(Schema):
    kind: str

    def check(self, data, path, errors):
        if self.kind in ("number", "integer"):
            valid = type(data) is int or (
                type(data) is float and isfinite(data)
                and (self.kind == "number" or data.is_integer())
            )
        else:
            valid = type(data) is PRIMITIVE_TYPES[self.kind]
        if not valid:
            errors.append((path, f"expected {self.kind}"))


@dataclass(frozen=True)
class ArraySchema(Schema):
    items: Schema | None
    minimum: int
    maximum: int | None

    def check(self, data, path, errors):
        if type(data) is not list:
            errors.append((path, "expected array"))
            return
        if len(data) < self.minimum:
            errors.append((path, "too few items"))
        if self.maximum is not None and len(data) > self.maximum:
            errors.append((path, "too many items"))
        if self.items is not None:
            for index, item in enumerate(data):
                self.items.collect(item, child_path(path, index), errors)


@dataclass(frozen=True)
class ObjectSchema(Schema):
    properties: dict[str, Schema]
    required: tuple[str, ...]
    additional: bool

    def check(self, data, path, errors):
        if type(data) is not dict:
            errors.append((path, "expected object"))
            return
        for key in self.required:
            if key not in data:
                errors.append((child_path(path, key), "required property missing"))
        for key, value in data.items():
            child = self.properties.get(key)
            if child is not None:
                child.collect(value, child_path(path, key), errors)
            elif not self.additional:
                errors.append((child_path(path, key), "additional property"))


KEYWORDS = {
    **{kind: set() for kind in PRIMITIVE_TYPES},
    "integer": set(),
    "number": set(),
    "array": {"items", "minItems", "maxItems"},
    "object": {"properties", "required", "additionalProperties"},
}


def compile_schema(spec):
    if type(spec) is not dict:
        raise ValueError("expected a schema object")
    kind = spec.get("type")
    nullable = isinstance(kind, list)
    if nullable:
        if len(kind) != 2 or kind.count("null") != 1:
            raise ValueError("nullable type must contain null and one other type")
        kind = next(item for item in kind if item != "null")
    if type(kind) is not str or kind not in KEYWORDS:
        raise ValueError("unsupported type")
    if spec.keys() - KEYWORDS[kind] - {"type"}:
        raise ValueError("unsupported keyword for this type")

    if kind == "array":
        for key in ("minItems", "maxItems"):
            if key in spec and (type(spec[key]) is not int or spec[key] < 0):
                raise ValueError("item bounds must be nonnegative integers")
        items = compile_schema(spec["items"]) if "items" in spec else None
        return ArraySchema(nullable, items, spec.get("minItems", 0), spec.get("maxItems"))
    if kind == "object":
        properties = spec.get("properties", {})
        required = spec.get("required", [])
        additional = spec.get("additionalProperties", True)
        if type(properties) is not dict or any(type(key) is not str for key in properties):
            raise ValueError("properties must be an object with string keys")
        if type(required) is not list or any(type(key) is not str for key in required):
            raise ValueError("required must be a list of strings")
        if len(set(required)) != len(required) or type(additional) is not bool:
            raise ValueError("expected unique required keys and a boolean additionalProperties")
        children = {key: compile_schema(child) for key, child in properties.items()}
        return ObjectSchema(nullable, children, tuple(required), additional)
    return PrimitiveSchema(nullable, kind)
```

## Interview Self-Check

```python
schema = compile_schema({
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "values": {"type": "array", "items": {"type": "integer"}, "minItems": 1},
        "note": {"type": ["string", "null"]},
    },
    "required": ["title"],
    "additionalProperties": False,
})

assert schema.validate({"title": "demo", "values": [2.0, 3], "note": None}) == []
assert schema.validate({"title": "demo"}) == []
assert schema.validate({"values": [1, True], "a/~b": 0}) == [
    ("/title", "required property missing"),
    ("/values/1", "expected integer"),
    ("/a~1~0b", "additional property"),
]
assert schema.validate({"title": None, "values": []}) == [
    ("/title", "expected string"),
    ("/values", "too few items"),
]
assert schema.validate([]) == [("", "expected object")]
assert compile_schema({"type": "object"}).validate({"extra": 2}) == []
assert compile_schema({"type": "number"}).validate(float("inf"))

nested = compile_schema({
    "type": "object",
    "properties": {
        "items": {
            "type": "array",
            "items": {"type": ["integer", "null"]},
            "maxItems": 1,
        },
    },
    "required": ["items"],
})
assert nested.validate({"items": [None]}) == []
assert nested.validate({}) == [("/items", "required property missing")]
assert nested.validate({"items": [None, 1.5]}) == [
    ("/items", "too many items"),
    ("/items/1", "expected integer"),
]
```

Each level visits only the fields or elements it needs to validate. Also account for required-key checks and path construction. The call stack grows with the nesting depth. Use an explicit stack for deeply nested data. The exercise compiler rejects unknown keywords and uses Python integers for array length constraints.

The nested example triggers both a container error and an element error. If the interface only needs the first error, let the traversal yield errors one at a time so the caller can take the first. Confirm whether the interface specifies error order before deciding whether to sort object keys.

**Follow-up on `$ref`.** Register schemas in advance. When encountering a reference, resolve the target URI against the base URI at the reference location, taking any enclosing `$id` into account. Use the fragment to locate the subschema, and build and cache nodes lazily. During recursive validation, track `(target schema, data path)` pairs on the current stack to detect a reference chain that revisits the same data location. Descending into a child changes the path, so validation can continue. [Draft-07 Core §8](https://json-schema.org/draft-07/draft-handrews-json-schema-01#rfc.section.8)

See the previous question, [11 · Dynamic Programming for GPU Document Batching](11-bucket-batching-dp.md).
