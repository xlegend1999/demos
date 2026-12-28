"""Start the app's own tests already signed in. test_gate.py covers the password."""

import pytest

from streamlit.testing.v1 import AppTest


@pytest.fixture(autouse=True)
def signed_in(monkeypatch, request):
    if "test_gate" in request.node.nodeid:
        return
    original = AppTest.from_file

    def from_file(*args, **kwargs):
        at = original(*args, **kwargs)
        at.session_state["signed_in"] = True
        return at

    monkeypatch.setattr(AppTest, "from_file", from_file)
