from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).parent.parent / "streamlit_app.py")


def open_app(password: str | None) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=30)
    at.secrets["unrelated"] = "x"  # use these secrets, not this computer's file
    if password is not None:
        at.secrets["password"] = password
    return at.run()


def is_closed(at: AppTest) -> bool:
    return not at.exception and not at.metric and not at.slider


def try_password(at: AppTest, attempt: str) -> AppTest:
    at.text_input(key="password_attempt").set_value(attempt)
    return at.button[0].click().run()


def test_only_the_right_password_opens_the_app() -> None:
    at = open_app("right")
    assert is_closed(at)
    for attempt in ("", "wrong", "Right"):
        at = try_password(at, attempt)
        assert is_closed(at) and at.error
    at = try_password(at, "right")
    assert not at.exception and at.metric and at.slider


def test_stays_closed_when_no_password_is_set() -> None:
    for password in (None, "", "  "):
        at = open_app(password)
        assert is_closed(at) and at.error and not at.text_input
