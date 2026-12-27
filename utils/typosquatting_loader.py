import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class TyposquattingLoader:

    @staticmethod
    def load_replacements():

        with open(
            str(PROJECT_ROOT / "data/typosquatting/replacements.json"),
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    @staticmethod
    def load_suspicious_words():

        with open(
            str(PROJECT_ROOT / "data/typosquatting/suspicious_words.json"),
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)
