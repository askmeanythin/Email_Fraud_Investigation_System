import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class TLDLoader:

    @staticmethod
    def load_tlds():

        with open(
            str(PROJECT_ROOT / "data/suspicious_tlds/tlds.json"),
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)
