REVOKE INSERT, UPDATE, DELETE ON vani_accounts FROM vani_runtime;
REVOKE SELECT, UPDATE, DELETE ON vani_events FROM vani_runtime;
REVOKE INSERT, UPDATE, DELETE ON vani_orders FROM vani_runtime;
GRANT UPDATE(status, updated) ON vani_orders TO vani_runtime;
REVOKE DELETE ON vani_cases FROM vani_runtime;
REVOKE UPDATE ON vani_tokens FROM vani_runtime;
