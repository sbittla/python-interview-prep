import pytest


def test_hierarchy_and_attributes(load):
    m = load("ex02_exception_hierarchy")
    for cls, code, status in [(m.ValidationError, "VALIDATION", 400),
                              (m.NotFoundError, "NOT_FOUND", 404),
                              (m.ConflictError, "CONFLICT", 409)]:
        assert issubclass(cls, m.AppError)
        assert (cls.code, cls.status) == (code, status)
    assert (m.AppError.code, m.AppError.status) == ("APP", 500)
    assert issubclass(m.NotFoundError, LookupError)


def test_app_error_payload(load):
    m = load("ex02_exception_hierarchy")
    err = m.ConflictError("dup", details={"username": "ada"})
    assert str(err) == "dup" and err.args == ("dup",)
    assert err.to_dict() == {"code": "CONFLICT", "message": "dup", "details": {"username": "ada"}}
    assert m.AppError("x").details == {}


def test_details_are_copied(load):
    m = load("ex02_exception_hierarchy")
    details = {"a": 1}
    err = m.AppError("x", details=details)
    details["a"] = 2
    assert err.details == {"a": 1}


def test_create_and_get(load):
    m = load("ex02_exception_hierarchy")
    svc = m.UserService()
    assert m.handle(svc, "create", username="ada", email="ada@example.com") == {
        "status": 200, "data": {"username": "ada", "email": "ada@example.com"}}
    assert m.handle(svc, "get", username="ada")["data"]["email"] == "ada@example.com"


def test_conflict_and_not_found(load):
    m = load("ex02_exception_hierarchy")
    svc = m.UserService()
    svc.create_user("ada", "ada@example.com")
    out = m.handle(svc, "create", username="ada", email="ada@example.com")
    assert out["status"] == 409 and out["error"]["code"] == "CONFLICT"
    out = m.handle(svc, "get", username="grace")
    assert out == {"status": 404, "error": {"code": "NOT_FOUND", "message": "no user 'grace'",
                                            "details": {"username": "grace"}}}


def test_not_found_hides_key_error(load):
    m = load("ex02_exception_hierarchy")
    with pytest.raises(m.NotFoundError) as info:
        m.UserService().get_user("nobody")
    assert info.value.__cause__ is None and info.value.__suppress_context__


@pytest.mark.parametrize("username, email, bad", [
    ("X!", "nope", {"username", "email"}),
    ("ab", "a@b.co", {"username"}),
    ("a" * 21, "a@b.co", {"username"}),
    ("ok_name", "a@@b.co", {"email"}),
    ("ok_name", "a@bco", {"email"}),
    (None, None, {"username", "email"}),
])
def test_validation(load, username, email, bad):
    m = load("ex02_exception_hierarchy")
    out = m.handle(m.UserService(), "create", username=username, email=email)
    assert out["status"] == 400 and set(out["error"]["details"]) == bad


def test_bugs_propagate(load):
    m = load("ex02_exception_hierarchy")
    with pytest.raises(KeyError):
        m.handle(m.UserService(), "delete", username="ada")
    with pytest.raises(TypeError):                 # wrong kwargs is a programming error
        m.handle(m.UserService(), "get", name="ada")
