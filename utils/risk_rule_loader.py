import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class RiskRuleLoader:

    @staticmethod
    def load_rules():

        with open(
            str(PROJECT_ROOT / "data/risk_rules/scoring_rules.json"),
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)
