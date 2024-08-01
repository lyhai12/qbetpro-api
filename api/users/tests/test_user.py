def test_user(user_admin):
    # check if username exists
    assert isinstance(user_admin.username, str)
    # check role is admin
    assert user_admin.role.name == "admin"
