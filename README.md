# Email Fraud Investigation & Reporting System

A Python tool by Priyanshu Gautam (VIT Vellore) for investigating suspicious
emails. It parses an `.eml` file, extracts indicators of compromise (IOCs),
checks sender authentication and domain tricks, analyses the content for
scam patterns, scores the risk with a rule-based engine, and produces a
terminal, JSON or HTML investigation report.

## The case that shaped this tool

The bundled sample looks like a Microsoft sign-in alert. SPF, DKIM and DMARC
all **pass**. A naive checker calls it legitimate — and the first version of
this tool did exactly that, scoring it 0/100.

Look closer: the sender is
`account-security-noreply@accountprotection.microsoft.com.securemail.io`.
Authentication passes for **securemail.io**, the registrable domain — not
for microsoft.com. The brand name is only a subdomain of someone else's
domain. Passing authentication for the wrong domain proves nothing about
the brand being claimed.

The brand-impersonation detector is now registrable-domain aware, and the
same sample scores **45/100, Suspicious Email**, with the reason stated.
That false negative, and fixing it, is the most important part of this
project: detection quality is measured by the honest-looking cases you
still catch, and by whether the system can explain itself.

## What it checks

- **Parsing** — headers, plain/HTML body, URLs, attachments
- **IOC extraction** — domains, IPs, email addresses, URLs
- **Brand impersonation** — brand token in a host whose registrable domain
  is not one of the brand's trusted domains (including digit substitutions
  like `paypa1`); trusted domains are never flagged
- **Typosquatting** — normalised domain compared against known brands
- **Domain age** — WHOIS creation date per registrable domain (skippable)
- **URL analysis** — IP-based URLs, shorteners, suspicious TLDs
- **Header authentication** — SPF / DKIM / DMARC results, Reply-To and
  Return-Path mismatches, overall sender consistency
- **Content analysis** — urgency language, credential requests, financial
  scam keywords (rule files under `data/content_rules/`)
- **Risk engine** — weighted rules (`data/risk_rules/scoring_rules.json`),
  score capped at 100, classified from Legitimate to High Risk Phishing

## Run it

```bash
pip install -r requirements.txt
python main.py                                   # bundled suspicious sample
python main.py path/to/email.eml                 # your own .eml file
python main.py email.eml --no-whois              # faster, offline
python main.py email.eml --json                  # machine-readable report
python main.py email.eml --html report.html      # HTML investigation report
python -m unittest discover -s tests -v
```

Sample results (offline, `--no-whois`):

| Sample | Score | Classification |
|---|---|---|
| `suspicious-microsoft.eml` | 45/100 | Suspicious Email |
| `phishing-paypal.eml` | 100/100 | High Risk Phishing |
| `legitimate-college.eml` | 0/100 | Legitimate Communication |

## Project layout

```text
main.py                 CLI + investigation pipeline
email_parser/           .eml parsing into an InvestigationObject
ioc_extraction/         domains, IPs, emails
domain_analysis/        brand impersonation, typosquatting, domain age
url_analysis/           IP URLs, shorteners, suspicious TLDs
header_analysis/        SPF/DKIM/DMARC, Reply-To, Return-Path, consistency
content_analysis/       urgency, credential-request, financial-scam rules
risk_engine/            weighted scoring + classification
reporting/              HTML report generation
utils/                  loaders, domain helpers, investigation model
data/                   brand list, keyword rules, scoring rules, samples
tests/                  offline unit tests
```

## Honest limitations

- Heuristic score, **not proof**. A low score is not a guarantee of safety;
  always verify through an official channel.
- Brand list is small and hand-maintained; unknown brands are not recognised.
- WHOIS lookups can be slow or fail for some TLDs; use `--no-whois` offline.
- Keyword content rules can false-positive on honest urgent mail, which is
  why no single signal decides the classification alone.
- Attachment analysis is filename-level only; files are never executed.
- Learning/portfolio project, not a replacement for a mail security gateway.
