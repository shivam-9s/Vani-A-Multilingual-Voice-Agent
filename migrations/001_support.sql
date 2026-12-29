CREATE TABLE IF NOT EXISTS vani_accounts (
 id uuid PRIMARY KEY, username text UNIQUE NOT NULL, password_hash text NOT NULL,
 staff boolean NOT NULL DEFAULT false, active boolean NOT NULL DEFAULT true
);
CREATE TABLE IF NOT EXISTS vani_tokens (
 digest text PRIMARY KEY, account uuid NOT NULL REFERENCES vani_accounts,
 expires timestamptz NOT NULL DEFAULT now()+interval '30 minutes'
);
CREATE INDEX IF NOT EXISTS vani_token_expiry ON vani_tokens(expires);
CREATE TABLE IF NOT EXISTS vani_orders (
 id text PRIMARY KEY, account uuid NOT NULL REFERENCES vani_accounts,
 status text NOT NULL CHECK(status IN ('processing','shipped','delivered','cancelled')),
 updated timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS vani_owner ON vani_orders(account);
CREATE TABLE IF NOT EXISTS vani_cases (
 id uuid PRIMARY KEY, account uuid NOT NULL REFERENCES vani_accounts,
 kind text NOT NULL CHECK(kind IN ('refund','complaint','human')),
 order_id text REFERENCES vani_orders, message text NOT NULL,
 state text NOT NULL DEFAULT 'open' CHECK(state IN ('open','assigned','closed')),
 agent uuid REFERENCES vani_accounts, reply text, created timestamptz NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX IF NOT EXISTS vani_refund_once ON vani_cases(order_id) WHERE kind='refund';
CREATE INDEX IF NOT EXISTS vani_case_owner ON vani_cases(account,created);
CREATE TABLE IF NOT EXISTS vani_events (
 actor uuid REFERENCES vani_accounts, action text NOT NULL, target text NOT NULL,
 created timestamptz NOT NULL DEFAULT now()
);
