"""Brand impersonation detection.

Key case this must catch: accountprotection.microsoft.com.securemail.io
The brand name is present, SPF/DKIM/DMARC can all pass, but they pass for
securemail.io -- the registrable domain -- not for microsoft.com.
Authentication passing for the wrong domain proves nothing about the brand.
"""
from difflib import SequenceMatcher

from utils.brand_loader import BrandLoader
from utils.domain_utils import registrable_domain, is_trusted


class BrandImpersonationDetector:
    def detect(self, investigation):
        brands = BrandLoader.load_brands()  # {brand: [trusted domains]}
        result = {"detected": False, "brand": None, "domain": None,
                  "confidence": 0, "reason": ""}
        hosts = list(investigation.ioc_domains)
        sender = investigation.sender or ""
        if "@" in sender:
            hosts.append(sender.split("@")[-1].strip(" >").lower())

        for host in hosts:
            host = host.lower().strip()
            reg = registrable_domain(host)
            for brand, trusted in brands.items():
                if is_trusted(host, trusted):
                    continue
                # Brand token appears in the host, but the registrable
                # domain is not one of the brand's real domains.
                normalized_host = host.replace("-", "").translate(str.maketrans({"1": "l", "0": "o", "3": "e", "5": "s"}))
                if brand in normalized_host:
                    result = {
                        "detected": True, "brand": brand, "domain": host,
                        "confidence": 95,
                        "reason": (f"'{brand}' appears in '{host}', but the "
                                   f"registrable domain is '{reg}', not "
                                   f"{' or '.join(trusted)}."),
                    }
                    investigation.brand_impersonation = result
                    return investigation
                similarity = SequenceMatcher(None, brand, reg.split(".")[0]).ratio()
                if similarity >= 0.85:
                    result = {
                        "detected": True, "brand": brand, "domain": host,
                        "confidence": round(similarity * 100, 2),
                        "reason": f"'{reg}' closely resembles brand '{brand}'.",
                    }
        investigation.brand_impersonation = result
        return investigation
