pagination_schema = {
    "type": "object",
    "properties": {
        "total_pages": {"type": "integer"},
        "count": {"type": "integer"},
        "page_size": {"type": "integer"},
    },
    "required": ["total_pages", "count", "page_size"],
}

error_schema = {
    "type": "object",
    "properties": {
        "^.*$": {
            "type": "object",
            "properties": {"^.*$": {"type": "array", "items": {"type": "string"}}},
        }
    },
}
