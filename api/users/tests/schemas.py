user_schema = {
    "type": "object",
    "properties": {
        "id": {"type": "integer"},
        "first_name": {"type": "string"},
        "last_name": {"type": "string"},
        "username": {"type": "string"},
        "email": {"type": "string", "format": "email"},
        "password_changed": {"type": "boolean"},
        "role": {"type": "string"},
        "shop": {"type": ["string", "null"]},
        "is_active": {"type": "boolean"},
        "created_at": {"type": "string"},
    },
    "required": [
        "id",
        "first_name",
        "last_name",
        "username",
        "email",
        "password_changed",
        "role",
        "shop",
        "is_active",
        "created_at",
    ],
}

role_schema = {
    "type": "object",
    "properties": {
        "id": {"type": "integer"},
        "name": {"type": "string"},
        "is_immutable": {"type": "boolean"},
        "created_at": {"type": "string"},
        "updated_at": {"type": "string"},
    },
    "required": [
        "id",
        "name",
        "is_immutable",
        "created_at",
        "updated_at",
    ],
}
