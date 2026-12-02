from reminderbot.core import handle


def test_help_lists_commands():
    assert "/add" in handle("/help", 1)


def test_start_shows_help():
    assert handle("/start", 1) == handle("/help", 1)


def test_unknown_command():
    assert "Unknown" in handle("/nope", 1)


def test_empty_message():
    assert "Unknown" in handle("   ", 1)
