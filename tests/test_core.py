from datetime import date

from reminderbot.core import handle

TODAY = date(2026, 12, 2)


def test_help_in_three_languages():
    assert "/add" in handle("/help", 1, TODAY)
    assert "plazos" in handle("/help", 1, TODAY, "es")
    assert "prazos" in handle("/help", 1, TODAY, "pt")


def test_start_shows_help():
    assert handle("/start", 1, TODAY) == handle("/help", 1, TODAY)


def test_unknown_and_empty():
    assert "Unknown" in handle("/nope", 1, TODAY)
    assert "Unknown" in handle("   ", 1, TODAY)
    assert "Desconocido".lower() in handle("hola", 1, TODAY, "es").lower()


def test_error_is_translated():
    assert "Esa fecha ya pasó" in handle("/add 2020-01-01 x", 1, TODAY, "es")
    assert "já passou" in handle("/add 2020-01-01 x", 1, TODAY, "pt")
