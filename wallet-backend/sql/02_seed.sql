-- Seed data for the local wallet backend.
-- Run after 01_schema.sql.
-- Test credentials: ACC-001 / testpass
-- Static bearer token: local-access-token-ACC-001

INSERT INTO mywallet.wallets (account_id, bal)
VALUES ('ACC-001', 500000000)
ON CONFLICT (account_id) DO NOTHING;

INSERT INTO mywallet.wallet_ledger (wallet_id, description, amount, bal_after)
SELECT id, 'Opening Balance', bal, bal
FROM mywallet.wallets
WHERE account_id = 'ACC-001'
ON CONFLICT (wallet_id, description) DO NOTHING;

-- SHA-256 of 'testpass'. For local testing only; use a real password hash
-- (argon2/bcrypt) and proper salt in any non-test environment.
INSERT INTO mywallet.app_users (username, account_id, password_hash)
VALUES (
    'ACC-001',
    'ACC-001',
    '13d249f2cb4127b40cfa757866850278793f814ded3c587fe5889e889a7a9f6c'
)
ON CONFLICT (username) DO NOTHING;

INSERT INTO mywallet.auth_tokens (token, refresh_token, account_id, expires_at)
VALUES (
    'local-access-token-ACC-001',
    'local-refresh-token-ACC-001',
    'ACC-001',
    now() + interval '1 day'
)
ON CONFLICT (token) DO NOTHING;
