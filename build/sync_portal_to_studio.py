#!/usr/bin/env python3
"""
Sync the latest client-portal/index.html snapshot into staff-dashboard/modules/mod-trips.html
so the Staff Studio live phone simulator & client export generator always match client-portal/index.html.
"""
import base64
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORTAL_HTML = ROOT / "client-portal" / "index.html"
MOD_TRIPS = ROOT / "staff-dashboard" / "modules" / "mod-trips.html"


def main():
    portal = PORTAL_HTML.read_text(encoding="utf-8")
    mod = MOD_TRIPS.read_text(encoding="utf-8")
    b64 = base64.b64encode(portal.encode("utf-8")).decode("ascii")
    updated, n = re.subn(
        r'(var PORTAL_SOURCE_HTML\s*=\s*\(function\(\)\s*\{\s*try\s*\{\s*var b64\s*=\s*")([^"]*)(";)',
        rf'\g<1>{b64}\g<3>',
        mod,
        count=1,
        flags=re.DOTALL,
    )
    assert n == 1, "Could not locate PORTAL_SOURCE_HTML in mod-trips.html"
    MOD_TRIPS.write_text(updated, encoding="utf-8")
    print(f"Synced {PORTAL_HTML.name} ({len(portal)}B) -> {MOD_TRIPS.name}")


if __name__ == "__main__":
    main()
