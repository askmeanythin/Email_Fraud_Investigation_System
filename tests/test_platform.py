"""Real offline tests. Run: python -m unittest discover -s tests -v"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from main import investigate
from utils.domain_utils import registrable_domain, is_trusted

SAMPLES = ROOT / "data" / "sample_emails"


class TestDomainUtils(unittest.TestCase):
    def test_registrable_domain(self):
        self.assertEqual(
            registrable_domain("accountprotection.microsoft.com.securemail.io"),
            "securemail.io")
        self.assertEqual(registrable_domain("vtop.vit.ac.in"), "vit.ac.in")
        self.assertEqual(registrable_domain("login.microsoft.com"), "microsoft.com")

    def test_trusted(self):
        self.assertTrue(is_trusted("login.microsoft.com", ["microsoft.com"]))
        self.assertFalse(is_trusted(
            "accountprotection.microsoft.com.securemail.io", ["microsoft.com"]))


class TestSamples(unittest.TestCase):
    def test_suspicious_microsoft_sample_is_flagged(self):
        """SPF/DKIM/DMARC pass -- but for securemail.io, not microsoft.com."""
        inv = investigate(SAMPLES / "suspicious-microsoft.eml", whois=False)
        self.assertTrue(inv.brand_impersonation["detected"])
        self.assertEqual(inv.brand_impersonation["brand"], "microsoft")
        self.assertGreaterEqual(inv.risk_score, 40)
        self.assertNotEqual(inv.classification, "Legitimate Communication")

    def test_phishing_sample_scores_high(self):
        inv = investigate(SAMPLES / "phishing-paypal.eml", whois=False)
        self.assertGreaterEqual(inv.risk_score, 60)
        self.assertEqual(inv.classification, "High Risk Phishing")

    def test_legitimate_sample_scores_low(self):
        inv = investigate(SAMPLES / "legitimate-college.eml", whois=False)
        self.assertLess(inv.risk_score, 20)
        self.assertFalse(inv.brand_impersonation["detected"])
        self.assertFalse(inv.typosquatting["detected"])


if __name__ == "__main__":
    unittest.main()
