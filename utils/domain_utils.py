"""Domain helpers shared by detectors."""

def registrable_domain(host: str) -> str:
    """Rough registrable domain: last 2 labels, 3 for co.in/ac.in style."""
    host = (host or "").lower().strip().strip(".")
    parts = host.split(".")
    if len(parts) >= 3 and parts[-2] in {"co", "ac", "gov", "org", "net"} and len(parts[-1]) == 2:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:]) if len(parts) >= 2 else host


def is_trusted(host: str, trusted_domains) -> bool:
    reg = registrable_domain(host)
    return any(reg == trusted or host.lower().endswith("." + trusted)
               for trusted in trusted_domains)
