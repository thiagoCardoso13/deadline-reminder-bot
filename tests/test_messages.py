import re

from reminderbot.messages import LANGS, MESSAGES


def test_all_languages_have_same_codes():
    for lang in LANGS:
        assert MESSAGES[lang].keys() == MESSAGES["en"].keys()


def test_all_languages_use_same_placeholders():
    for code, english in MESSAGES["en"].items():
        wanted = set(re.findall(r"{(\w+)}", english))
        for lang in LANGS:
            assert set(re.findall(r"{(\w+)}", MESSAGES[lang][code])) == wanted, (lang, code)
