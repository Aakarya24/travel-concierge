#!/usr/bin/env python3
"""
Pack all unpacked modular micro-frontends (staff-dashboard/modules/mod-*.html)
into the single self-contained staff-dashboard/index.html bundle.
"""
import base64
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX_HTML = ROOT / "staff-dashboard" / "index.html"
MODS_DIR = ROOT / "staff-dashboard" / "modules"


def main():
    html = INDEX_HTML.read_text(encoding="utf-8")
    packed = 0
    for mod_file in sorted(MODS_DIR.glob("mod-*.html")):
        mod_id = mod_file.stem
        raw = mod_file.read_text(encoding="utf-8")
        b64 = base64.b64encode(raw.encode("utf-8")).decode("ascii")
        pattern = rf'(<script[^>]*id="{re.escape(mod_id)}"[^>]*>)(.*?)(</script>)'
        if not re.search(pattern, html, flags=re.DOTALL):
            raise RuntimeError(f"Placeholder tag <script id=\"{mod_id}\"> not found in {INDEX_HTML}")
        html = re.sub(pattern, rf"\g<1>{b64}\g<3>", html, count=1, flags=re.DOTALL)
        packed += 1
        print(f"  [packed] {mod_id:<14} raw={len(raw):>7}B  b64={len(b64):>7}B")

    INDEX_HTML.write_text(html, encoding="utf-8")
    sha = hashlib.sha256(INDEX_HTML.read_bytes()).hexdigest()[:16]
    print(f"\nSUCCESS: Packed {packed} modules -> {INDEX_HTML} (sha256:{sha}...)")


if __name__ == "__main__":
    main()
