import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class BrandLoader:

    @staticmethod
    def load_brands():

        with open(
            str(PROJECT_ROOT / "data/brand_database/trusted_brands.json"),
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)
