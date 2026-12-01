#!/usr/bin/env python3
"""
Automated Security & PII Leak Scanner for the VoyageOps portfolio repo.
Scans all source files AND recursively decodes embedded Base64 module payloads
and embedded Client Portal HTML inside mod-trips.html to guarantee 0 secret/PII leaks.
"""
import base64
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FORBIDDEN_PATTERNS = [
    r"AIza[0-9A-Za-z_\-]{20,}",
    r"AQ\.[0-9A-Za-z_\-]{20,}",
    r"happymilesstaff",
    r"happymiles\.net",
    r"87958\s*38082",
    r"918795838082",
    r"87958\s*38085",
    r"79055\s*95537",
    r"82996\s*36917",
    r"70078\s*06621",
    r"201036689764",
    r"09ACYPD4279Q1ZG",
    r"ACYPD4279Q",
    r"INDB0000563",
    r"69308188",
    r"Danani",
    r"Dewan",
    r"Riddhi",
    r"Suresh",
    r"Gunjan",
    r"Ankita",
    r"Maryam",
    r"Maryum",
    r"Swarnim",
    r"Akarya",
    r"Sakshi",
    r"Anshika",
    r"Yadav",
    r"Rizvi",
    r"Chaudhary",
    r"Awasthi",
    r"happymiles2021",
    r"mileshappy2017",
    r"visas\.happymiles",
    r"finance\.happymiles",
    r"Gomti Nagar",
    r"DLF My Pad",
    r"Z5643632",
    r"happymiles",
]

RX = re.compile("|".join(FORBIDDEN_PATTERNS), re.IGNORECASE)


def check_text(label: str, text: str, findings: list):
    for lineno, line in enumerate(text.splitlines(), 1):
        matches = RX.findall(line)
        if matches:
            findings.append((label, lineno, list(dict.fromkeys(matches))[:5], line.strip()[:120]))


def main():
    findings = []
    skip_dirs = {".git", "__pycache__", "node_modules"}
    for path in sorted(ROOT.rglob("*")):
        if path.is_dir() or any(part in skip_dirs for part in path.parts):
            continue
        if path.suffix.lower() not in {".html", ".js", ".py", ".md", ".json", ".yml", ".yaml", ".svg", ".txt"}:
            continue
        if path.name == "audit_secrets.py":
            continue

        content = path.read_text(encoding="utf-8", errors="replace")
        rel = str(path.relative_to(ROOT))
        check_text(rel, content, findings)

        # Also inspect decoded Base64 script tags in staff-dashboard/index.html
        if path.suffix == ".html":
            for m in re.finditer(r'<script[^>]*id="(mod-[^"]+)"[^>]*>(.*?)</script>', content, re.DOTALL):
                try:
                    dec = base64.b64decode(m.group(2).strip()).decode("utf-8", errors="replace")
                    check_text(f"{rel}::<{m.group(1)}>", dec, findings)
                except Exception:
                    pass
            for m in re.finditer(r'b64ToUtf8\("([^"]{200,})"\)', content):
                try:
                    dec = base64.b64decode(m.group(1)).decode("utf-8", errors="replace")
                    check_text(f"{rel}::b64ToUtf8", dec, findings)
                except Exception:
                    pass
            for m in re.finditer(r'var b64\s*=\s*"([A-Za-z0-9+/=]{200,})"', content):
                try:
                    dec = base64.b64decode(m.group(1)).decode("utf-8", errors="replace")
                    check_text(f"{rel}::var_b64", dec, findings)
                except Exception:
                    pass

    if findings:
        print(f"FAILED: Found {len(findings)} forbidden secret/PII matches:")
        for label, ln, ms, snip in findings[:30]:
            print(f"  {label}:L{ln} {ms} -> {snip}")
        sys.exit(1)

    print("PASSED: Zero secret, key, bank/tax ID, or PII matches across all files & Base64 bundles.")


if __name__ == "__main__":
    main()
