# VoyageOps — Luxury Travel Agency ERP & VIP Client Concierge

[![Static Deploy Ready](https://img.shields.io/badge/Deploy-GitHub%20Pages%20%7C%20Static-00183C?style=for-the-badge)](./.github/workflows/pages.yml)
[![Zero Secrets Audit](https://img.shields.io/badge/Security-0%20Secrets%20Verified-10B981?style=for-the-badge)](./tests/audit_secrets.py)
[![Micro-Frontend Architecture](https://img.shields.io/badge/Architecture-12%20Sandboxed%20Modules-F5C542?style=for-the-badge)](./ARCHITECTURE.md)

**VoyageOps** is a full-lifecycle operational ERP and client-facing travel companion engineered for high-touch luxury travel agencies, award-travel desks, and boutique concierges.

> **Interactive Sandbox Ready:** Open [`index.html`](./index.html), [`staff-dashboard/index.html`](./staff-dashboard/index.html), or [`client-portal/index.html?trip=HM-DEMO-2026`](./client-portal/index.html?trip=HM-DEMO-2026) directly in any browser with **zero login wall** and **pre-seeded synthetic demo data**. All real credentials, API keys, bank/tax identifiers, and PII have been removed.

---

## Showcase Gallery

| Staff Operations Command Center | Check-in Command & Excel Sheet |
|---|---|
| ![Staff Command Center](./docs/screenshots/staff_command_center.png) | ![Checkin Sheet](./docs/screenshots/staff_checkin_sheet.png) |

| AI Trips Studio & Phone Simulator | VIP Client Concierge (Flights & Voucher Modal) |
|---|---|
| ![Trips Studio](./docs/screenshots/staff_trips_studio.png) | ![Client Portal Voucher](./docs/screenshots/client_portal_voucher_modal.png) |

---

## Core Engineering & Product Highlights

### 1. Staff Operations ERP ([`staff-dashboard/`](./staff-dashboard/index.html))
- **12 Isolated Micro-Frontends** ([`modules/`](./staff-dashboard/modules/)): Tasks & Check-ins, Multi-Currency Tickets, Hotels, Tours, Transfers, Travel Insurance, Visas, GST Invoices & Credit Notes, Loyalty Members, Corporate Card Spend, Miles Bank Lending Ledger, and AI Trips Studio.
- **Automated Flight Check-in & SLA Matrix**: Tracks 24h/48h check-in open windows, seat/meal/FFP readiness, **`Ticket Cancelled`** status lockouts, an inline Excel-style **`CHECKIN SHEET`**, and 1-click CSV exports.
- **Multi-Currency Quoting & Award Valuation**: Built-in `INR`, `USD`, `EUR`, `GBP`, `AED`, `SGD`, `CHF`, and `JPY` formatting with automated **Actual Fare** and **Per Point Value (`(Revenue Fare - Taxes) / Miles`)** calculations.
- **GST Accounting & Revenue Analytics**: Financial-year invoice numbering, CGST/SGST vs. IGST state detection, FIFO receipt reconciliation, and Admin-only month-by-month Earnings analytics.
- **Instant Role-Based Access Control (RBAC) Preview**: Click **Switch Role** in the bottom-left sidebar to compare **Managing Director (Admin)** vs. **Ticketing / Hospitality / Finance** permissions live.

### 2. Multimodal AI Concierge Studio ([`mod-trips.html`](./staff-dashboard/modules/mod-trips.html))
- **Live Smartphone Simulator**: Edits mirror in real time inside a side-by-side interactive mobile viewport via `postMessage`.
- **Bring-Your-Own Gemini Key + Offline Fallback**: Click `🔑 BYO Gemini Key` to optionally test Google Gemini multimodal extraction on arbitrary PDFs, Excel workbooks, or ticket screenshots (stored strictly in your browser `localStorage`), or run the built-in offline NLP demo parser immediately with zero configuration.

### 3. Client VIP Concierge PWA ([`client-portal/`](./client-portal/index.html))
- **Flagship Synthetic Trip (`HM-DEMO-2026`)**: *Julian & Maya Sterling — Swiss Alpine & Lake Lucerne Retreat*.
- **Connecting Flight Duration & Layover Cards**: Automatically derives leg flight durations and layover badges between multi-segment flights.
- **Interactive Tour Vouchers & Transfers**: Dedicated excursions cards with embedded SVG/PDF/Image Voucher Viewer modal (`#voucher-viewer-modal`) plus complete pick-up/drop-off transfer manifests.
- **Live Destination Weather**: Dynamic city geocoding + 24-hour forecast fetched live via the Open-Meteo API.

---

## Quick Start & Build Toolchain

### Run Locally (Recommended)
```bash
# Serve via Python (no npm install required)
python -m http.server 8080
```
Then open:
- **Portfolio Launchpad:** `http://localhost:8080/index.html`
- **Staff Operations ERP:** `http://localhost:8080/staff-dashboard/index.html`
- **VIP Client Concierge:** `http://localhost:8080/client-portal/index.html?trip=HM-DEMO-2026`

### Modular Development & Verification
```bash
# Rebuild client portal sync inside mod-trips simulator
python build/sync_portal_to_studio.py

# Pack all 12 unpacked modules into single-file staff-dashboard/index.html
python build/pack_dashboard.py

# Run automated zero-secret / PII leak scanner
python tests/audit_secrets.py

# Run JS syntax checks + headless Edge E2E suite & regenerate screenshots
python tests/verify_portfolio_e2e.py
```

---

## Repository Layout

```text
├── index.html                        # Interactive Portfolio Launchpad
├── ARCHITECTURE.md                   # System architecture, HMB bridge & data model
├── staff-dashboard/
│   ├── index.html                    # Packed single-file ERP deployment + Demo Seed
│   └── modules/                      # Unpacked vanilla JS micro-frontends (12 modules)
│       ├── mod-tasks.html            # Tasks, Check-ins & Excel Checkin Sheet
│       ├── mod-tickets.html          # Flights, Quotes, Actual Fare & PPV analytics
│       ├── mod-trips.html            # AI Trips Studio + Live Mobile Simulator
│       ├── mod-invoices.html         # GST Tax/Proforma/Credit Note Engine
│       └── ...                       # Hotels, Tours, Transfers, Visas, Cards, Miles Bank
├── client-portal/
│   ├── index.html                    # Standalone Client VIP Concierge PWA
│   ├── manifest.json                 # PWA install metadata
│   └── LOGO.svg                      # Vector agency brand asset
├── build/
│   ├── pack_dashboard.py             # Packs modules/*.html -> staff-dashboard/index.html
│   └── sync_portal_to_studio.py      # Syncs client-portal/index.html -> mod-trips.html
├── tests/
│   ├── audit_secrets.py              # Recursive secret/PII scanner (inc. Base64 payloads)
│   └── verify_portfolio_e2e.py       # Node syntax check + Selenium Edge E2E suite
└── docs/screenshots/                 # Verified demo screenshots
```

---

## Security & Optional Cloud Deployment

- **Zero Hardcoded Secrets:** Verified by [`tests/audit_secrets.py`](./tests/audit_secrets.py) across source files and Base64-packed module bundles.
- **Optional Firebase Backend:** Populate `HM_FIREBASE` in [`staff-dashboard/index.html`](./staff-dashboard/index.html) and `HM_FIREBASE_CONFIG` in [`client-portal/index.html`](./client-portal/index.html) with your own Firebase Web App credentials to switch seamlessly from browser sandbox mode to multi-user Firestore persistence.

---

## License

Released under the [MIT License](./LICENSE).
