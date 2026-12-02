-- Schema for the local wallet backend.
-- Run with: psql "$DATABASE_URL" -f sql/01_schema.sql

CREATE SCHEMA IF NOT EXISTS mywallet;

CREATE TABLE IF NOT EXISTS mywallet.wallets (
    id BIGSERIAL PRIMARY KEY,
    account_id TEXT NOT NULL UNIQUE,
    bal BIGINT NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS mywallet.wallet_ledger (
    id BIGSERIAL PRIMARY KEY,
    wallet_id BIGINT NOT NULL REFERENCES mywallet.wallets(id),
    description TEXT NOT NULL,
    amount BIGINT NOT NULL,
    bal_after BIGINT NOT NULL,
    UNIQUE (wallet_id, description)
);

CREATE TABLE IF NOT EXISTS mywallet.app_users (
    username TEXT PRIMARY KEY,
    account_id TEXT NOT NULL UNIQUE REFERENCES mywallet.wallets(account_id),
    password_hash TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS mywallet.auth_tokens (
    token TEXT PRIMARY KEY,
    refresh_token TEXT UNIQUE,
    account_id TEXT NOT NULL REFERENCES mywallet.wallets(account_id),
    expires_at TIMESTAMPTZ NOT NULL DEFAULT (now() + interval '1 day')
);
