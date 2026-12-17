-- W4-2_Database_Schema.sql | PostgreSQL 15+ Production Schema for Dual Payment Gateway Integration
-- Enforces FR-01..FR-10, NFR-01 (idempotency), NFR-03 (no raw PAN), NFR-04 (audit >=18m), NFR-05 (LGPD masking).

CREATE TABLE IF NOT EXISTS orders (
    order_id          VARCHAR(64) PRIMARY KEY,
    customer_key      VARCHAR(64) NOT NULL, -- Pseudonymized customer_unique_id (NFR-05 LGPD)
    order_total       NUMERIC(12, 2) NOT NULL CHECK (order_total > 0),
    currency          CHAR(3) NOT NULL DEFAULT 'BRL',
    order_status      VARCHAR(32) NOT NULL CHECK (
        order_status IN ('created', 'pending', 'partial_pending', 'approved', 'declined', 'failed', 'expired', 'canceled', 'settled', 'refund_pending', 'refunded')
    ),
    purchase_ts       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    approved_ts       TIMESTAMPTZ,
    expires_at        TIMESTAMPTZ,          -- 72h TTL for boleto / partial_pending (FR-02, D-08)
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS payments (
    payment_id        VARCHAR(64) PRIMARY KEY,
    order_id          VARCHAR(64) NOT NULL REFERENCES orders(order_id),
    gateway_used      VARCHAR(32) NOT NULL CHECK (gateway_used IN ('gateway_a_t1', 'gateway_b_t2')),
    routing_hint      VARCHAR(32) NOT NULL DEFAULT 'STANDARD',
    sla_target_hours  INTEGER NOT NULL CHECK (sla_target_hours IN (12, 24, 48, 72)),
    payment_status    VARCHAR(32) NOT NULL,
    correlation_id    VARCHAR(64) NOT NULL,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS payment_legs (
    leg_id            BIGSERIAL PRIMARY KEY,
    payment_id        VARCHAR(64) NOT NULL REFERENCES payments(payment_id),
    order_id          VARCHAR(64) NOT NULL REFERENCES orders(order_id),
    payment_seq       INTEGER NOT NULL CHECK (payment_seq >= 1),
    method            VARCHAR(24) NOT NULL CHECK (method IN ('credit_card', 'debit_card', 'boleto', 'voucher')),
    amount            NUMERIC(12, 2) NOT NULL CHECK (amount > 0),
    installments      INTEGER NOT NULL DEFAULT 1 CHECK (installments >= 1),
    payment_token     VARCHAR(128),         -- Tokenized ref only; raw PAN/CVV never stored (NFR-03)
    leg_status        VARCHAR(24) NOT NULL CHECK (
        leg_status IN ('created', 'reserved', 'pending', 'approved', 'declined', 'voided', 'expired', 'settled', 'refunded')
    ),
    gateway_ref       VARCHAR(128),
    boleto_url        TEXT,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (order_id, payment_seq)
);

CREATE TABLE IF NOT EXISTS idempotency_keys (
    idempotency_key   UUID PRIMARY KEY,
    endpoint          VARCHAR(64) NOT NULL,
    request_sha256    CHAR(64) NOT NULL,
    response_status   INTEGER NOT NULL,
    response_body     JSONB NOT NULL,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at        TIMESTAMPTZ NOT NULL  -- 24h TTL cleanup index (FR-03, NFR-01)
);

CREATE TABLE IF NOT EXISTS webhook_events (
    event_id          VARCHAR(128) PRIMARY KEY, -- Deduplicates gateway retries (FR-07)
    gateway           VARCHAR(32) NOT NULL,
    event_type        VARCHAR(48) NOT NULL,
    payment_id        VARCHAR(64) REFERENCES payments(payment_id),
    payload_sha256    CHAR(64) NOT NULL,
    raw_payload       JSONB NOT NULL,
    processed_at      TIMESTAMPTZ,
    received_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS settlements (
    settlement_id     VARCHAR(64) PRIMARY KEY,
    order_id          VARCHAR(64) NOT NULL,
    payment_seq       INTEGER NOT NULL,
    gateway           VARCHAR(32) NOT NULL,
    gross_amount      NUMERIC(12, 2) NOT NULL,
    mdr_fee           NUMERIC(12, 2) NOT NULL,
    net_amount        NUMERIC(12, 2) NOT NULL,
    expected_settlement_date DATE NOT NULL,
    actual_settlement_date   DATE NOT NULL,
    bank_credit_ref   VARCHAR(64),
    ingested_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS reconciliation_breaks (
    break_id          BIGSERIAL PRIMARY KEY,
    recon_run_date    DATE NOT NULL,
    order_id          VARCHAR(64) NOT NULL,
    payment_seq       INTEGER NOT NULL,
    issue_type        VARCHAR(32) NOT NULL CHECK (issue_type IN ('missing', 'duplicate', 'amount_mismatch', 'late')),
    expected_net      NUMERIC(12, 2),
    actual_net        NUMERIC(12, 2),
    resolution_status VARCHAR(24) NOT NULL DEFAULT 'open' CHECK (resolution_status IN ('open', 'in_review', 'resolved')),
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (recon_run_date, order_id, payment_seq, issue_type)
);

CREATE TABLE IF NOT EXISTS sla_alerts (
    alert_id          BIGSERIAL PRIMARY KEY,
    order_id          VARCHAR(64) NOT NULL REFERENCES orders(order_id),
    sla_tier          VARCHAR(24) NOT NULL, -- e.g. '12h_hv_card', '24h_default', '48h_hv_boleto', '72h_boleto'
    elapsed_hours     NUMERIC(8, 2) NOT NULL,
    alerted_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (order_id, sla_tier)             -- Prevents repeated 15m alert spam (FR-09, NFR-07)
);

CREATE TABLE IF NOT EXISTS payment_audit_log (
    audit_id          BIGSERIAL PRIMARY KEY,
    order_id          VARCHAR(64) NOT NULL,
    payment_id        VARCHAR(64),
    actor             VARCHAR(48) NOT NULL, -- 'api', 'poller', 'webhook_worker', 'recon_job', 'ops'
    from_state        VARCHAR(32),
    to_state          VARCHAR(32) NOT NULL,
    correlation_id    VARCHAR(64) NOT NULL,
    metadata          JSONB NOT NULL DEFAULT '{}'::jsonb,
    occurred_at       TIMESTAMPTZ NOT NULL DEFAULT NOW() -- Append-only; retain >= 18 months (NFR-04)
);

-- Operational indexes for 15-minute poller, SLA monitor, and daily 3-way reconciliation
CREATE INDEX IF NOT EXISTS idx_orders_open_sla ON orders (order_status, purchase_ts)
    WHERE order_status IN ('pending', 'partial_pending');
CREATE INDEX IF NOT EXISTS idx_legs_pending_boleto ON payment_legs (method, leg_status, updated_at)
    WHERE method = 'boleto' AND leg_status = 'pending';
CREATE INDEX IF NOT EXISTS idx_settlements_recon_key ON settlements (order_id, payment_seq);
CREATE INDEX IF NOT EXISTS idx_idempotency_expires ON idempotency_keys (expires_at);
