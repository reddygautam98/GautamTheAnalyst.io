# API Requirement Specification & Field Mapping (Week 4 • Core #2)

**Version:** 2.1 (OpenAPI + Schema + HMAC Upgrade) | **Status:** Ready for Engineering Build  
**OpenAPI 3.0.3 Contract:** [W4-2_openapi.yaml](W4-2_openapi.yaml)  
**Database DDL:** [W4-2_Database_Schema.sql](W4-2_Database_Schema.sql)  
**Postman v2.1 Suite:** [W4-2_Payment_Gateway_Postman_Collection.json](W4-2_Payment_Gateway_Postman_Collection.json)  
**Base URL (Mock/Sandbox):** `https://api.payments-demo.internal/v1`  
**Auth:** `Authorization: Bearer <token>` (OAuth2 Client Credentials)  
**Idempotency:** Required `Idempotency-Key` (UUID v4) header on all mutating `POST` requests (`24h` Redis/PostgreSQL TTL; SHA-256 payload hash verified on replay).

---

## 1. Endpoints Overview (`API-01` to `API-04`)

| API ID | Method & Path | Purpose | Timeout | Retry Policy | Failover Rule |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **API-01** | `POST /v1/payments` | Create & route single or split-payment order (`Gateway A` primary, `B` backup) | `5s` | 3x (`1s, 3s, 9s`) same key | Failover to `B` **only** on `5xx`/timeout; **never** on `4xx` issuer decline |
| **API-02** | `GET /v1/payments/{payment_id}` | Poll current status (`15m` async boleto fallback) | `5s` | 3x on `5xx`/network | Read-only; queries owning `gateway_used` stored in `payments` |
| **API-03** | `POST /v1/webhooks/gateway` | Receive auth/settlement event (`event_id` deduplicated) | `2s` ack | Gateway retries up to 5x | Verify HMAC + timestamp, enqueue durably, return `200 OK` |
| **API-04** | `POST /v1/refunds` | Initiate full/partial idempotent refund on original gateway | `10s` | 3x same key | Never cross-route refund to backup gateway |

---

## 2. Webhook HMAC-SHA256 Signing Specification (`FR-07` / `NFR-03`)

Every inbound `POST /v1/webhooks/gateway` call must include both headers:
- `X-Gateway-Timestamp`: Unix epoch seconds (UTC) when the gateway sent the webhook.
- `X-Gateway-Signature`: `sha256=<lowercase_hex_digest>`

**Exact Verification Algorithm:**
1. Reject with `401 INVALID_SIGNATURE` if `|current_utc_epoch - X-Gateway-Timestamp| > 300` seconds (replay protection).
2. Construct the canonical signing string using the **exact raw UTF-8 HTTP request body bytes** (no JSON re-serialization):
   ```text
   signing_string = "{X-Gateway-Timestamp}.{raw_utf8_body}"
   expected_sig   = "sha256=" + hmac_sha256_hex(gateway_webhook_secret, signing_string)
   ```
3. Compare `X-Gateway-Signature` and `expected_sig` using constant-time comparison (`hmac.compare_digest`).
4. Check `webhook_events.event_id` (`UNIQUE` constraint) before applying ledger changes; duplicate `event_id` deliveries return `200 OK` with `{"status": "duplicate_ignored"}`.

---

## 3. Standard HTTP Error Matrix & Client Handling

| HTTP Code | Error Code | Meaning | Automated Client Action |
|---|---|---|---|
| `200` / `201` | `OK` / `CREATED` | Payment/refund created or cached replay (`X-Idempotent-Replay: true`) | Persist `payment_id`, follow state machine |
| `400` | `SPLIT_SUM_MISMATCH` | `ABS(SUM(legs.amount) - order_total) > R$ 0.01` | Reject atomically; alert checkout UI; **0 charges** |
| `401` / `403` | `INVALID_SIGNATURE` | Missing/invalid Bearer token, HMAC mismatch, or stale timestamp (`>300s`) | Drop webhook; log security alert; return `401` |
| `402` | `ISSUER_DECLINED` | Card/bank decline (`insufficient_funds`, `do_not_honor`) | **No failover**; void any reserved voucher leg (`D-08`); prompt alternate method |
| `409` | `IDEMPOTENCY_CONFLICT` | Same `Idempotency-Key` reused with a different SHA-256 request body | Reject without charging; page Engineering |
| `429` | `RATE_LIMITED` | Gateway throttle hit | Honor `Retry-After` header with jitter |
| `502` / `503` / `504` | `GATEWAY_UNAVAILABLE` | Upstream timeout (`>5s`) or outage | Retry bounded `1s/3s/9s`, then failover to Gateway B |

---

## 4. Canonical Request & Response Payloads

### `API-01`: `POST /v1/payments` — Request (Split Payment, High-Value `H3` Rule)
```json
{
  "order_id": "ord_br_94821",
  "currency": "BRL",
  "order_total": 420.50,
  "customer_unique_id": "cust_u_8921a",
  "routing_hint": "PRIMARY_HIGH_VALUE",
  "legs": [
    { "seq": 1, "method": "boleto", "amount": 300.00, "installments": 1 },
    { "seq": 2, "method": "voucher", "amount": 120.50, "installments": 1 }
  ]
}
```

### `API-01`: `POST /v1/payments` — Response (`201 Created`)
```json
{
  "payment_id": "pay_01J9X7K2",
  "order_id": "ord_br_94821",
  "gateway_used": "gateway_a_t1",
  "status": "partial_pending",
  "sla_target_hours": 72,
  "idempotent_replay": false,
  "created_at": "2026-12-17T10:15:00Z",
  "legs": [
    { "seq": 1, "method": "boleto", "amount": 300.00, "status": "pending", "boleto_url": "https://pay.gateway-a.internal/boleto/blk_94821" },
    { "seq": 2, "method": "voucher", "amount": 120.50, "status": "reserved" }
  ]
}
```

### `API-02`: `GET /v1/payments/{payment_id}` — Response (`200 OK`)
```json
{
  "payment_id": "pay_01J9X7K2",
  "order_id": "ord_br_94821",
  "gateway_used": "gateway_a_t1",
  "status": "approved",
  "sla_target_hours": 72,
  "approved_at": "2026-12-17T18:42:10Z",
  "legs": [
    { "seq": 1, "method": "boleto", "amount": 300.00, "status": "approved" },
    { "seq": 2, "method": "voucher", "amount": 120.50, "status": "approved" }
  ]
}
```

### `API-03`: `POST /v1/webhooks/gateway` — Request (`event_id` Deduplicated)
```json
{
  "event_id": "evt_20261217_001",
  "payment_id": "pay_01J9X7K2",
  "order_id": "ord_br_94821",
  "payment_sequential": 1,
  "gateway": "gateway_a_t1",
  "event_type": "payment.approved",
  "gross_amount": 300.00,
  "mdr_fee": 3.50,
  "net_amount": 296.50,
  "settlement_date": "2026-12-18",
  "occurred_at": "2026-12-17T18:42:10Z"
}
```

### `API-04`: `POST /v1/refunds` — Request & Response (`201 Created`)
```json
// Request
{
  "order_id": "ord_br_94821",
  "payment_id": "pay_01J9X7K2",
  "amount": 300.00,
  "reason": "customer_cancellation"
}

// Response (201 Created)
{
  "refund_id": "ref_01J9Y1M8",
  "payment_id": "pay_01J9X7K2",
  "gateway_used": "gateway_a_t1",
  "amount": 300.00,
  "status": "refund_pending",
  "idempotent_replay": false,
  "created_at": "2026-12-18T09:05:00Z"
}
```

### Standard `ErrorResponse` (`400` / `401` / `402` / `409` / `429` / `503`)
```json
{
  "error_code": "SPLIT_SUM_MISMATCH",
  "message": "Sum of payment legs (400.00) does not match order_total (420.50) within R$ 0.01 tolerance.",
  "correlation_id": "corr_8f2a9c10",
  "retryable": false
}
```

---

## 5. Field Mapping Table (API JSON <-> PostgreSQL DB <-> Olist / Settlement Schema)

| API JSON Field | Type | PostgreSQL DB Column | Olist / Settlement Field | Validation / Rule |
|---|---|---|---|---|
| `order_id` | `string` | `payments.order_id` | `olist_orders.order_id` | Non-null FK; unique order lifecycle |
| `payment_id` | `string` | `payments.payment_id` | `sim_settlements.settlement_id` | UUID/opaque PK; paired with `(order_id, payment_sequential)` for 3-way recon |
| `legs[].seq` | `int` | `payment_legs.payment_seq` | `payment_sequential` | `>= 1`; `UNIQUE(order_id, payment_seq)` |
| `legs[].method` | `enum` | `payment_legs.method` | `payment_type` | `credit_card`, `debit_card`, `boleto`, `voucher` |
| `legs[].amount` | `decimal(12,2)` | `payment_legs.amount` | `payment_value` | `> 0`; `ABS(SUM(legs) - order_total) <= 0.01` |
| `gross_amount` | `decimal(12,2)` | `settlements.gross_amount` | `sim_settlements.gross_amount` | Reconciled against order sum (`KPI-5`) |
| `mdr_fee` | `decimal(12,2)` | `settlements.mdr_fee` | `sim_settlements.mdr_fee` | Verified against contracted gateway tier |
| `net_amount` | `decimal(12,2)` | `settlements.net_amount` | `sim_settlements.net_amount` | Must equal `gross_amount - mdr_fee` (`±0.01`) |
| `settlement_date` | `date` | `settlements.actual_settlement_date` | `sim_settlements.actual_settlement_date` | Compared to `expected_settlement_date` (`T+1` A / `T+2` B, `KPI-4`) |

---

## 6. Non-Functional Requirements Summary (`NFR-01` to `NFR-07`)
- **PCI-DSS & LGPD (`NFR-03`, `NFR-05`):** Zero raw PAN/CVV storage (tokenized refs only); mask/omit direct customer PII from logs, SLA alerts, and analytical tables.
- **Availability & Resilience (`NFR-06`):** Dual-gateway checkout uptime `>= 99.95%` with automated circuit breaker (`5` consecutive `5xx`/timeouts or `> 20%` `5xx` over `60s`).
- **Audit & Observability (`NFR-04`, `NFR-07`):** Append-only `payment_audit_log` retained `>= 18 months`; structured JSON logs tagged with `correlation_id`, `order_id`, `payment_id`, and `gateway_used`.
