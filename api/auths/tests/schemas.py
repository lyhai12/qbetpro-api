from users.tests.schemas import user_schema

login_schema = {
    "type": "object",
    "properties": {
        "user_schema": user_schema,
        "tenant": {"type": "string"},
        "tokens": {
            "type": "object",
            "properties": {
                "access": {"type": "string"},
                "refresh": {"type": "string"},
            },
            "required": ["access", "refresh"],
        },
        "permissions": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "module_type": {"type": "string"},
                    "permissions": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["module_type", "permissions"],
            },
        },
        "shop": {
            "type": "object",
            "properties": {
                "agent": {"type": ["string", "null"]},
                "name": {"type": ["string", "null"]},
                "min_stake": {"type": ["string", "null"]},
                "max_stake": {"type": ["string", "null"]},
                "deposit": {"type": ["string", "null"]},
                "min_retaintion": {"type": ["integer", "null"]},
                "max_retaintion": {"type": ["integer", "null"]},
                "duration": {"type": ["string", "null"]},
                "region": {"type": ["string", "null"]},
                "commission": {"type": ["integer", "null"]},
                "is_active": {"type": "boolean"},
            },
            "required": [
                "agent",
                "name",
                "min_stake",
                "max_stake",
                "deposit",
                "min_retaintion",
                "max_retaintion",
                "duration",
                "region",
                "commission",
                "is_active",
            ],
        },
    },
    "required": ["user", "tenant", "tokens", "permissions", "shop"],
}
