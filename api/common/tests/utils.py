from common.tests.schemas import pagination_schema


def get_paginated_schema(item_schema: dict) -> dict:
    res = {
        "type": "object",
        "properties": {
            "page_metadata": pagination_schema,
            "results": {"type": "array", "items": item_schema},
        },
        "required": ["page_metadata", "results"],
    }
    return res


def get_schema_from_dict(data):
    if isinstance(data, dict):
        properties = {}
        required = []
        for key, value in data.items():
            properties[key] = get_schema_from_dict(
                value
            )  # Recursively generate schema for nested objects
            required.append(key)  # Mark all keys as required
        return {"type": "object", "properties": properties, "required": required}
    elif isinstance(data, list):
        if len(data) > 0:
            # Assume homogeneous list, get schema of the first element
            return {"type": "array", "items": get_schema_from_dict(data[0])}
        else:
            # Empty list case
            return {"type": "array", "items": {}}
    elif isinstance(data, str):
        return {"type": "string"}
    elif isinstance(data, int):
        return {"type": "integer"}
    elif isinstance(data, float):
        return {"type": "number"}
    elif isinstance(data, bool):
        return {"type": "boolean"}
    elif data is None:
        return {"type": "null"}
    else:
        return {"type": "string"}
