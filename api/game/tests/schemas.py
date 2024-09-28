game_schema = {
    "type": "object",
    "properties": {
        "id": {"type": "integer"},
        "name": {"type": "string"},
        "icon": {"type": "string"},
        "init_number": {"type": "integer"},
        "is_active": {"type": "boolean"},
        "created_at": {"type": "string"},
        "updated_at": {"type": "string"},
    },
    "required": [
        "id",
        "name",
        "icon",
        "init_number",
        "is_active",
        "created_at",
        "updated_at",
    ],
}
