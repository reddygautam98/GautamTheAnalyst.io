# BRD / FRD — Data-Driven Dual Payment Gateway Integration (Week 4)

**Project:** Data-Driven Requirements: Using Transaction Analysis to Specify, Test and Justify a Payment Gateway Integration  
**Prepared by:** T. Gautam Reddy, Business Analyst  
**Version:** 2.0 (Engineering-Ready & Full Traceability Upgrade) | **Status:** Ready for Engineering & QA Build (Gate 4)  
**Data Provenance Note:** Metrics come from the executed Week 2 pipeline (`Gate 2 PASSED 8/8`, DuckDB SQL 100% parity, `pytest 6/6 passed`) on real `olist_customers_dataset.csv` paired with simulated companion orders/items/payments files (`99,441` orders, `R$ 14,939,445.52` GMV; `111` orders / `0.11%` lack a payment row and appear as `unknown`). Settlement KPIs (`KPI-4`, `KPI-5`) come from an isolated `SIMULATED` layer. Financial ROI figures are modeled estimates with open assumptions.

---

## 1. Executive Summary & Business Requirements (`BR-01` to `BR-06`)

The business currently operates on a single payment gateway with no documented timeout, retry, or idempotency rules (`P2`, `P4`), no proactive SLA breach alerting (`P5`), and manual month-end spreadsheet reconciliation (`P6`, `P7`).

| ID | Business Requirement | Target KPI | Modeled Value / Scope Decision |
| :--- | :--- | :--- | :--- |
| **BR-01** | Eliminate blind spots and premature cancellations on asynchronous boleto payments (`14.11%` breach rate vs. `0.125%` card) | `KPI-1`, `KPI-2` | Cuts manual pending checks across `~19.3%` of orders |
| **BR-02** | Prioritize high-value orders (`>= R$ 302.80`) onto a faster `T+1` gateway with automated failover on upstream `5xx`/timeouts | `KPI-1`, `KPI-2`, `KPI-3` | Protects top-decile GMV where P90 lag is `1.40x` rest (`43.23h` vs `30.80h`) |
| **BR-03** | Enforce atomic split-payment orchestration and UUID `Idempotency-Key` guarantees across multi-leg orders (`3,287` orders / `3.31%`) | `KPI-2`, `KPI-3` | Eliminates partial captures and retry double-charges |
| **BR-04** | Deliver proactive Ops SLA alerting and HMAC-secured real-time webhook ingestion (`<= 2s` ack) | `KPI-2`, `KPI-3` | Replaces manual Operations pending chasing (`P5`) |
| **BR-05** | Automate daily 3-way reconciliation across transactions, gateway settlements, and bank credits with exception classification | `KPI-4`, `KPI-5`, `KPI-6` | Targets `60%` base Ops savings (`R$ 24,336/yr`; `374.4 hrs/yr`) |
| **BR-06** | Reject unvalidated engineering scope (peak-hour predictive autoscaling & state-level routing) based on negative hypothesis results | Budget & Scope Control | Saves sprint capacity (`H2 p=0.395`, `H5 p=0.775`); **Net Year-1 ROI `R$ 53,271`** (`Payback 5.29 mo`) |

---

## 2. Full End-to-End Traceability Matrix (`F -> BR -> FR/NFR -> API -> UAT -> Impact`)

| Finding ID | Week 2 Evidence | BR | Functional / Non-Functional Req. | API ID & Endpoint | UAT Case(s) | Decision & ROI / Scope Line |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **F-01** (`H1 Held`) | Boleto median `32.80h` vs. card `0.38h` (`85.57x`, `p=0.0`); `14.11%` breach | **BR-01** | **FR-01, FR-02** | **API-02** `GET /v1/payments/{id}`, **API-03** `POST /v1/webhooks/gateway` | `UAT-01, UAT-02, UAT-03` | **D-02 (Must Have):** `72h` checkout UX + `15m` poller; feeds recovered revenue |
| **F-02** (`H3 Held`) | Top-10% cutoff `R$ 302.80`; P90 lag `1.40x` rest (`43.23h` vs `30.80h`) | **BR-02** | **FR-04, FR-06, NFR-06** | **API-01** `POST /v1/payments` | `UAT-06, UAT-07, UAT-08, UAT-09` | **D-03 (Must Have):** Gateway A (`T+1`) primary + failover on `5xx` only |
| **F-03** (`H4 Held`) | Split breach `6.78%` vs. `2.71%` single (`+4.07 pts`, `p=7.62e-43`) | **BR-03** | **FR-03, FR-05, NFR-01** | **API-01** `POST /v1/payments` | `UAT-04, UAT-05, UAT-10, UAT-11, UAT-12` | **D-04, D-08 (Must Have):** Atomic `SUM(legs)` + deterministic rollback + idempotency |
| **F-04** (`Sim Recon`) | Gateway B late `6.08%` vs. A `1.91%`; break rate `0.59%` (`100,853` txns) | **BR-04, BR-05** | **FR-07, FR-08, FR-09, FR-10, NFR-02..05, NFR-07** | **API-03** `POST /v1/webhooks/gateway`, **API-04** `POST /v1/refunds` | `UAT-13..UAT-23` | **D-06 (Should Have):** Daily 3-way recon (`R$ 24,336/yr` Ops savings) + Ops alerts |
| **F-05** (`H2 Not held`) | Peak hrs `[11,14,15]` breach `2.87%` vs `2.84%` (`p=0.395`) | **BR-06** | Excluded from v1.0 | N/A — Deferred | `UAT-24` | **D-01 (Won't Have):** Avoids unvalidated peak autoscaling cost |
| **F-06** (`H5 Control OK`) | SP/RJ/MG `2.86%` vs. other `2.82%` (`p=0.775`) | **BR-06** | No geographic routing | N/A — Control | N/A | **D-05 (Won't Have):** Confirms delays are payment-rail driven, not regional |

---

## 3. Scope & MoSCoW Prioritization

- **Must Have:** Dual-gateway routing (`Gateway A` primary `T+1`, `Gateway B` failover `T+2`), `Idempotency-Key` enforcement (`24h` TTL), bounded retry (`3x`: `1s/3s/9s`), async webhook (`<= 2s` ack) + `15m` boleto fallback polling, atomic split-payment orchestration (`D-08` compensation rule), and LGPD/PCI-DSS controls.
- **Should Have:** Real-time Ops SLA breach alerting (deduplicated per order/tier) and automated Finance 3-way reconciliation job (`missing`, `duplicate`, `amount_mismatch`, `late`).
- **Could Have:** Dynamic gateway failover based on trailing 15-minute error rates; Finance exception dashboard UI.
- **Won't Have (v1.0):** Peak-hour predictive autoscaling (**`D-01`**, `H2 p = 0.395`), state-level routing (**`D-05`**, `H5 p = 0.775`), and full chargeback/dispute portal (Appendix only).

---

## 4. Functional Requirements (`FR-01` to `FR-10` with BDD Acceptance Criteria)

### FR-01: Async Boleto Status Polling & Fallback Reconciliation (`API-02`)
- **Given** a boleto payment remains in `pending` (or `partial_pending`) with no confirmed webhook after 15 minutes of issuance,
- **When** the scheduled polling job executes every 15 minutes,
- **Then** the platform calls `GET /v1/payments/{payment_id}`, updates leg and order status upon confirmation, and never emits duplicate fulfilment notifications.

### FR-02: Clear Boleto SLA Messaging at Checkout
- **Given** a customer selects `boleto` during checkout,
- **When** the payment slip is generated,
- **Then** the checkout UI displays the `72h` approval window and prevents automated order expiration before `72h` has elapsed.

### FR-03: Idempotency-Key Enforcement on All Mutating Requests (`API-01`, `API-04`, `P2`)
- **Given** a `POST /v1/payments` or `POST /v1/refunds` request includes an `Idempotency-Key` (UUID v4) already stored within `24h`,
- **When** the payload SHA-256 hash matches the original request,
- **Then** the API returns the cached response with `X-Idempotent-Replay: true` and `0` new gateway charges; if the payload hash differs, it returns `HTTP 409 IDEMPOTENCY_CONFLICT`.

### FR-04: High-Value Priority Routing (`API-01`, `H3 Held`)
- **Given** an order's `order_total >= R$ 302.80` (locked top-decile cutoff),
- **When** `POST /v1/payments` routes the payment,
- **Then** the router selects **Gateway A (`T+1`)** as primary, sets `routing_hint = PRIMARY_HIGH_VALUE`, and triggers a priority Ops SLA alert if pending past `12h` (card) or `48h` (boleto).

### FR-05: Atomic Split-Payment Orchestration & Deterministic Compensation (`API-01`, `H4 Held`, `D-08`)
- **Given** a `POST /v1/payments` request contains `legs.length > 1`,
- **When** validating and executing legs,
- **Then** the platform enforces:
  1. **Pre-flight Sum Check:** Reject immediately with `HTTP 400 SPLIT_SUM_MISMATCH` if `ABS(SUM(legs.amount) - order_total) > R$ 0.01` (`0` gateway calls).
  2. **Synchronous Split (`voucher + credit_card/debit_card`):** Reserve/hold Leg 1 (`voucher`) first; if Leg 2 (`card`) declines (`402`) or fails after bounded retries, **immediately void/release Leg 1 (`voucher`)** and set order status to `failed` (never leaving an orphan voucher debit).
  3. **Asynchronous Split (`voucher + boleto`):** Reserve/hold Leg 1 (`voucher`) and issue Leg 2 (`boleto`), holding the order in `partial_pending` with a `72h` expiration TTL; transition to `approved` only when `SUM(confirmed_legs) == order_total`, or auto-void the voucher and transition to `expired` if `boleto` expires unpaid at `72h`.

### FR-06: Bounded Timeout & Exponential-Backoff Retry (`API-01`, `P2`, `P4`)
- **Given** a synchronous gateway call (`credit_card`/`debit_card`) exceeds `5 seconds` or returns `HTTP 5xx`,
- **When** the retry handler executes,
- **Then** it retries up to `3 times` with backoff (`1s`, `3s`, `9s`) reusing the **same `Idempotency-Key`**, failing over to Gateway B only when the circuit breaker triggers or retries exhaust on `5xx`/timeout — **never** failing over on `402 ISSUER_DECLINED`.

### FR-07: HMAC-Verified Webhook Processing (`API-03`, `P3`)
- **Given** a gateway invokes `POST /v1/webhooks/gateway` with `X-Gateway-Signature` and `X-Gateway-Timestamp`,
- **When** the platform receives the request,
- **Then** it verifies `|now - X-Gateway-Timestamp| <= 300s` and constant-time matches `HMAC-SHA256(secret, "{timestamp}.{raw_body}")`, deduplicates on `event_id`, responds `HTTP 200` within `2s`, and processes ledger transitions asynchronously.

### FR-08: Automated Daily 3-Way Reconciliation (`P6`, `P7`)
- **Given** daily gateway settlement CSVs and bank credit feeds arrive,
- **When** the scheduled daily reconciliation batch runs (`02:00 UTC`),
- **Then** it joins `(order_id, payment_sequential)` across `payment_legs` vs. `settlements` vs. bank credits and flags `missing`, `duplicate`, `amount_mismatch` (`|net - expected_net| > R$ 0.01`), and `late` (`actual_settlement_date > expected_settlement_date`) into `reconciliation_breaks`.

### FR-09: Real-Time SLA Breach Alerting with Deduplication (`P5`)
- **Given** an unapproved order breaches its SLA tier (`12h` HV card, `24h` standard card/debit/voucher, `48h` HV boleto, `72h` standard boleto),
- **When** the 15-minute SLA monitor evaluates open orders,
- **Then** it emits an alert to Operations (`order_id`, `gateway`, `payment_type`, `elapsed_lag_hours`) once per `(order_id, sla_tier)` via `sla_alerts` deduplication.

### FR-10: Idempotent Refund Endpoint (`API-04`)
- **Given** an eligible `approved` or `settled` payment requires full or partial cancellation,
- **When** Operations invokes `POST /v1/refunds` with a valid `Idempotency-Key`,
- **Then** the platform calls the **originating gateway (`A` or `B` — never cross-routed)**, records the refund transaction, and links it to the daily reconciliation ledger.

---

## 5. Non-Functional Requirements (`NFR-01` to `NFR-07`)

- **NFR-01 (Reliability & Idempotency):** Zero duplicate charges under retry storms; enforced by `UNIQUE(idempotency_key)` (`24h` TTL) and `UNIQUE(event_id)` on `webhook_events`.
- **NFR-02 (Performance & Latency):** Webhook acknowledgement `<= 2.0s` (P95); synchronous card routing timeout `5.0s` per attempt; `GET /v1/payments/{id}` timeout `5.0s`; `POST /v1/refunds` timeout `10.0s`.
- **NFR-03 (Security & PCI-DSS Scope):** TLS 1.2+, OAuth2 Bearer auth, HMAC-SHA256 + `±300s` replay protection on webhooks, zero raw PAN/CVV persistence (tokenized gateway references only).
- **NFR-04 (Auditability):** Every state transition, gateway failover, and reconciliation break is written append-only to `payment_audit_log` with immutable UTC timestamps (`>= 18 months` retention).
- **NFR-05 (LGPD Privacy & PII Masking):** Logs, SLA alerts, and analytical exports must never contain raw customer names, emails, CPFs, or full ZIP codes; `customer_unique_id` is stored as an opaque/hashed key and raw PII fields are masked/excluded from operational queues.
- **NFR-06 (Availability & Circuit Breaker):** Dual-gateway checkout path availability `>= 99.95%`; circuit breaker opens after `5` consecutive `5xx`/timeouts or `> 20%` `5xx` rate over `60s` (routing traffic to Gateway B for `30s` cool-down before half-open probe).
- **NFR-07 (Observability):** Structured JSON logs emitted with `correlation_id`, `order_id`, `payment_id`, `gateway_used`, and `latency_ms`; progressive canary rollout (`5% -> 25% -> 100%`) with automatic rollback if 5-minute checkout `5xx` rate exceeds `1.5%`.

---

## 6. Build Artifacts Cross-Reference

- **OpenAPI 3.0.3 Contract:** [W4-2_openapi.yaml](W4-2_openapi.yaml)
- **PostgreSQL DDL Schema:** [W4-2_Database_Schema.sql](W4-2_Database_Schema.sql)
- **API Spec & Field Mapping:** [W4-2_API_Spec_and_Field_Mapping.md](W4-2_API_Spec_and_Field_Mapping.md)
- **Postman v2.1 Test Suite:** [W4-2_Payment_Gateway_Postman_Collection.json](W4-2_Payment_Gateway_Postman_Collection.json)
- **TO-BE Architecture Diagram:** [W4-3_TO-BE_Payment_Flow_Figma.svg](W4-3_TO-BE_Payment_Flow_Figma.svg)
- **State Machine & Ops Runbook:** [W4-5_State_Machine_and_Engineering_Runbook.md](W4-5_State_Machine_and_Engineering_Runbook.md) & [W4-5_Payment_State_Machine.svg](W4-5_Payment_State_Machine.svg)
- **UAT Plan (24 Cases):** [W4-4_UAT_Plan_24_Test_Cases.csv](W4-4_UAT_Plan_24_Test_Cases.csv)
