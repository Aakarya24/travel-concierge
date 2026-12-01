# System Architecture — VoyageOps Platform

VoyageOps is engineered as a **zero-runtime-dependency, edge-cacheable static system** split into a modular Staff ERP shell, twelve sandboxed iframe micro-frontends, and a companion mobile-first VIP Client Concierge PWA.

---

## 1. High-Level Topology

```
+-------------------------------------------------------------------------+
|  staff-dashboard/index.html (Host Shell, RBAC, Persistence, Switcher)  |
|                                                                         |
|  +---------------------------+      +--------------------------------+  |
|  | Persistence Layer         |      | Sandboxed Micro-Frontend Host  |  |
|  | - Cloud: Firestore (opt.) |<---->| <script id="mod-*" base64>     |  |
|  | - Sandbox: localStorage   |      | Decoded on demand into         |  |
|  +---------------------------+      | <iframe srcdoc="...">          |  |
|                                     +--------------------------------+  |
|                                        ^            |                   |
|                 postMessage (HMB)      |            | postMessage       |
|                                        |            v                   |
|  +-------------------------------------------------------------------+  |
|  |  12 Modules: tasks/checkins, tickets, hotels, tours, transfers,   |  |
|  |  insurance, visas, invoices, members, cards, milesbank, trips     |  |
|  +-------------------------------------------------------------------+  |
+-------------------------------------------------------------------------+
                                                      |
                            Embedded Source Sync      | (live postMessage
                            & Trip JSON Publish       |  preview / DB)
                                                      v
+-------------------------------------------------------------------------+
|  client-portal/index.html (VIP Client Concierge PWA)                    |
|  - Dynamic Open-Meteo geocoding weather   - Tour Voucher Modal          |
|  - Connecting flight layover computation  - Dual currency + Phrasebook  |
+-------------------------------------------------------------------------+
```

---

## 2. Micro-Frontend Bridge Protocol (`HMB`)

Each module runs inside an isolated `<iframe>` via `srcdoc` decoded from Base64 `<script type="text/plain" id="mod-*">` blocks (zero CORS/file-origin blocks even on `file://`!).

Communication flows over a lightweight event-driven `postMessage` ORM bridge (`HMB`):
1. **Host -> Module (`ctx`)**: User session, RBAC flags (`admin`, `inv`, `invEdit`), UI mode (`local` vs `live`), and workspace settings.
2. **Host -> Module (`data`)**: Initial snapshot and incremental updates for subscribed collections (`MODS[name].colls`).
3. **Host -> Module (`nav`)**: Deep-link subview routing and quick-action modal triggers (e.g., `New task`, `Checkin Sheet`).
4. **Module -> Host (`write`, `download`, `toast`, `trip_sync`)**: Optimistic local state updates queued sequentially per document key with error recovery.

---

## 3. Domain Highlights

### Check-in SLA State Machine & Sheet View (`mod-tasks.html`)
- Watches booking departure timestamps (`YYYY-MM-DD HH:MM`) against airline check-in windows (24h/48h/72h) and automatically escalates urgency.
- Includes explicit **`Ticket Cancelled`** status propagation across both interactive task cards and the inline Excel-style **`CHECKIN SHEET`** + UTF-8 BOM CSV export.

### Multi-Currency Ticketing & Point Valuation (`mod-tickets.html`, `mod-invoices.html`)
- Unified `CUR_MAP` formatter across `INR`, `USD`, `EUR`, `GBP`, `AED`, `SGD`, `CHF`, and `JPY` with formatted client quote HTML & WhatsApp text builders.
- Award valuation analytics compute net cents/paise per mile:
  $$\text{Per Point Value} = \frac{\text{Revenue Fare} - \text{Taxes}}{\text{Number of Miles}}$$
- Supports Tax Invoices, Proforma Invoices, Credit Notes, CGST/SGST vs. IGST state splitting, and FIFO payment allocation.

### Multimodal AI Concierge & Smartphone Simulator (`mod-trips.html`)
- Live split-pane editor projecting directly into an embedded `client-portal/index.html` iframe via `postMessage({ hm_preview_trip })`.
- Dual AI extraction path:
  - **BYO Gemini Key**: Browser-local key storage (`localStorage`) supporting PDFs, ticket screenshots, and SheetJS-parsed Excel/CSV inputs across multi-model failover.
  - **Offline Deterministic NLP Fallback**: Zero-key regex + destination knowledge base extraction for instant offline demonstrations.

---

## 4. Build & Bundling Pipeline

```bash
# 1. Edit client-portal/index.html or staff-dashboard/modules/mod-*.html
# 2. Sync updated client-portal into mod-trips phone simulator
python build/sync_portal_to_studio.py

# 3. Pack all 12 modules into staff-dashboard/index.html
python build/pack_dashboard.py

# 4. Run zero-secret scan & E2E verification
python tests/audit_secrets.py
python tests/verify_portfolio_e2e.py
```
