"""Self-contained HTML investigation report (no external assets)."""
import html
import json
from dataclasses import asdict
from pathlib import Path


def _section(title, data):
    body = html.escape(json.dumps(data, indent=2, default=str)) if data else "—"
    return f"<h2>{html.escape(title)}</h2><pre>{body}</pre>"


def generate_html_report(investigation, output_path):
    inv = investigation
    score = inv.risk_score
    colour = "#c62828" if score >= 60 else "#ef6c00" if score >= 40 else \
        "#f9a825" if score >= 20 else "#2e7d32"
    sections = "".join([
        _section("Brand impersonation", inv.brand_impersonation),
        _section("Typosquatting", inv.typosquatting),
        _section("Authentication (SPF / DKIM / DMARC)",
                 {"spf": inv.spf_analysis, "dkim": inv.dkim_analysis,
                  "dmarc": inv.dmarc_analysis}),
        _section("Sender consistency", inv.sender_consistency_analysis),
        _section("Content analysis",
                 {"urgency": inv.urgency_analysis,
                  "credential_request": inv.credential_request_analysis,
                  "financial_scam": inv.financial_scam_analysis}),
        _section("URL analysis", inv.url_analysis),
        _section("Domain age", inv.domain_age),
        _section("IOCs", {"domains": inv.ioc_domains, "ips": inv.ioc_ips,
                          "emails": inv.ioc_emails, "urls": inv.ioc_urls}),
        _section("Attachments", inv.attachments),
    ])
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Email Investigation Report</title>
<style>body{{font-family:Segoe UI,Arial,sans-serif;max-width:860px;margin:32px auto;
padding:0 18px;color:#1a1a2e}}pre{{background:#f4f6fb;border:1px solid #d9e0f0;
border-radius:8px;padding:12px;overflow:auto;font-size:13px}}
.score{{font-size:40px;font-weight:700;color:{colour}}}</style></head><body>
<h1>Email Investigation Report</h1>
<p><b>Subject:</b> {html.escape(inv.subject or '—')}<br>
<b>From:</b> {html.escape(inv.sender or '—')}<br>
<b>To:</b> {html.escape(inv.recipient or '—')}<br>
<b>Date:</b> {html.escape(inv.date or '—')}</p>
<p class="score">{score}/100</p>
<p><b>Classification:</b> {html.escape(inv.classification)}</p>
{sections}
<p><i>Heuristic score, not proof. Verify through an official channel before
acting on any email.</i></p>
</body></html>"""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(page, encoding="utf-8")
    return str(path)


def investigation_to_dict(investigation):
    return asdict(investigation)
