# Amazon 面试备考 · 12 递归 Schema 校验

[同类练习与自测](../study/01-algorithms.md#解析校验与切分)

**RE / MLE · Hard · 现场编码**。材料为 2026-03-21 的一则面试记录。面试先约定输入是已解析的 JSON 树，Schema 编译一次并重复使用，校验返回错误列表，空列表表示通过。

## 先约定支持的规则

- **对象。** `properties` 为已声明字段指定 Schema，`required` 只检查键是否存在。`additionalProperties` 采用布尔开关，默认允许额外字段。必填字段也能接受 `null`，前提是其类型允许 `null`。
- **列表和基本类型。** `items` 可为所有元素指定同一个 Schema，支持 `minItems` 和 `maxItems`。基本类型支持字符串、布尔、整数、数字、`null`。`integer` 接受 `2.0`，因为小数部分为零。布尔值与数值分别校验，字符串 `"2"` 不做类型转换。
- **可空与错误路径。** 可空用 `"type": ["string", "null"]` 这样的类型数组表示。错误以 `(JSON Pointer, message)` 返回，根路径是空串，键里的 `~` 和 `/` 依次转义为 `~0` 和 `~1`。缺少必填键时给出它本应出现的路径。 [Draft-07 Validation](https://json-schema.org/draft-07/draft-handrews-json-schema-validation-01) · [RFC 6901](https://www.rfc-editor.org/rfc/rfc6901#section-3)

## 代码

练习子集要求每个节点显式声明 `type`，类型数组只支持一种非空类型加 `null`。编译器按类型构造校验对象。每个类型负责自己的规则，校验过程共用一个错误列表。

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

## 面试自测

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

各层只遍历当前要检查的字段或元素，另计检查必填键和构造路径字符串的开销。校验的调用栈与嵌套深度成正比，深层数据可以改用显式栈。练习编译器会拒绝未知关键字，数组长度约束使用 Python 整数。

上面的嵌套例同时触发容器和元素错误。若接口只要最早一条错误，可以把遍历改成逐个产出错误，让调用方取首项。先确认顺序是否写入接口约定，再决定要不要对对象键排序。

**追问 `$ref`。** 预先登记 Schema，遇到引用时，根据所在位置的 base URI（含上层 `$id` 的影响）解析目标 URI，再按片段定位子 Schema，延迟构造并缓存节点。递归校验要追踪当前栈上的 `(目标 Schema, 数据路径)`，防止引用链在同一个数据位置反复兜圈。递归到孩子时路径发生变化，可以继续校验。 [Draft-07 Core §8](https://json-schema.org/draft-07/draft-handrews-json-schema-01#rfc.section.8)

上一题见 [11 · GPU 文档分桶 DP](11-bucket-batching-dp.md)。
