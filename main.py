"""Email Fraud Investigation & Reporting System.

Usage:
  python main.py                              # bundled suspicious sample
  python main.py path/to/email.eml            # investigate your own .eml
  python main.py email.eml --no-whois         # skip slow WHOIS lookups
  python main.py email.eml --json             # machine-readable report
  python main.py email.eml --html report.html # also write an HTML report
"""
import argparse
import json
import sys
from pathlib import Path

from email_parser.parser import EmailParser
from ioc_extraction.email_extractor import EmailExtractor
from ioc_extraction.domain_extractor import DomainExtractor
from ioc_extraction.ip_extractor import IPExtractor
from domain_analysis.brand_impersonation import BrandImpersonationDetector
from domain_analysis.typosquatting import TyposquattingDetector
from domain_analysis.domain_age import DomainAgeAnalyzer
from url_analysis.ip_url_detector import IPURLDetector
from url_analysis.shortened_url_detector import ShortenedURLDetector
from url_analysis.suspicious_tld_detector import SuspiciousTLDDetector
from header_analysis.authentication_analyzer import AuthenticationAnalyzer
from header_analysis.reply_to_analyzer import ReplyToAnalyzer
from header_analysis.return_path_analyzer import ReturnPathAnalyzer
from header_analysis.sender_consistency_analyzer import SenderConsistencyAnalyzer
from content_analysis.content_analyzer import ContentAnalyzer
from risk_engine.risk_calculator import RiskCalculator
from risk_engine.classifier import EmailClassifier
from reporting.html_report import generate_html_report, investigation_to_dict

DEFAULT_SAMPLE = Path(__file__).parent / "data" / "sample_emails" / "suspicious-microsoft.eml"


def investigate(path, whois=True):
    """Run the full pipeline and return the InvestigationObject."""
    inv = EmailParser().parse_email(str(path))
    inv = EmailExtractor().extract(inv)
    inv = DomainExtractor().extract(inv)
    inv = IPExtractor().extract(inv)
    inv = BrandImpersonationDetector().detect(inv)
    inv = TyposquattingDetector().detect(inv)
    inv = DomainAgeAnalyzer().analyze(inv, enabled=whois)
    inv = IPURLDetector().analyze(inv)
    inv = ShortenedURLDetector().analyze(inv)
    inv = SuspiciousTLDDetector().analyze(inv)
    inv = AuthenticationAnalyzer().analyze(inv)
    inv = ReplyToAnalyzer().analyze(inv)
    inv = ReturnPathAnalyzer().analyze(inv)
    inv = SenderConsistencyAnalyzer().analyze(inv)
    inv = ContentAnalyzer().analyze(inv)
    inv = RiskCalculator().calculate(inv)
    inv = EmailClassifier().classify(inv)
    return inv


def print_summary(inv):
    print("\n===== FINAL RESULT =====")
    print(f"Subject        : {inv.subject}")
    print(f"From           : {inv.sender}")
    print(f"Risk Score     : {inv.risk_score}/100")
    print(f"Classification : {inv.classification}")
    print("\n===== KEY FINDINGS =====")
    print("Brand impersonation:", inv.brand_impersonation)
    print("Typosquatting:", inv.typosquatting)
    print("SPF / DKIM / DMARC:", inv.spf_analysis.get("result"),
          "/", inv.dkim_analysis.get("result"),
          "/", inv.dmarc_analysis.get("result"))
    print("Sender consistency:", inv.sender_consistency_analysis)
    print("Urgency:", inv.urgency_analysis)
    print("Credential requests:", inv.credential_request_analysis)
    print("Financial scam:", inv.financial_scam_analysis)
    print("IOC domains:", inv.ioc_domains)
    print("IOC URLs:", inv.ioc_urls[:5])
    print("\nHeuristic score, not proof. Verify through an official channel.")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Investigate a suspicious .eml file")
    parser.add_argument("email", nargs="?", default=str(DEFAULT_SAMPLE),
                        help=".eml file to investigate (default: bundled sample)")
    parser.add_argument("--no-whois", action="store_true",
                        help="skip WHOIS domain-age lookups (faster, offline)")
    parser.add_argument("--json", action="store_true", help="print JSON report")
    parser.add_argument("--html", metavar="PATH", help="also write an HTML report")
    args = parser.parse_args(argv)

    if not Path(args.email).exists():
        parser.error(f"file not found: {args.email}")
    inv = investigate(args.email, whois=not args.no_whois)
    if args.html:
        print(f"HTML report written: {generate_html_report(inv, args.html)}")
    if args.json:
        print(json.dumps(investigation_to_dict(inv), indent=2, default=str))
    else:
        print_summary(inv)
    return 0


if __name__ == "__main__":
    sys.exit(main())
