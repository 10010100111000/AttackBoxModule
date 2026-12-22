CREATE TABLE public.audit_marker (
  id integer PRIMARY KEY,
  marker text NOT NULL
);
INSERT INTO public.audit_marker (id, marker)
VALUES (1, 'TTP{footprinting_postgres_7a2f1c}');

CREATE TABLE public.app_config (
  config_key text PRIMARY KEY,
  config_value text NOT NULL
);
INSERT INTO public.app_config (config_key, config_value)
VALUES
  ('finance_user', 'finance_ro'),
  ('finance_hash_format', 'PostgreSQL MD5'),
  ('finance_password_hash', 'md5' || md5('password' || 'finance_ro'));

CREATE SCHEMA finance AUTHORIZATION postgres;
REVOKE ALL ON SCHEMA finance FROM PUBLIC;
GRANT USAGE ON SCHEMA finance TO finance_ro;

CREATE TABLE finance.audit_archive (
  id integer PRIMARY KEY,
  marker text NOT NULL
);
INSERT INTO finance.audit_archive (id, marker)
VALUES (1, 'TTP{footprinting_postgres_private_6e28b4}');

GRANT USAGE ON SCHEMA public TO admin;
GRANT SELECT ON public.audit_marker, public.app_config TO admin;
GRANT SELECT ON finance.audit_archive TO finance_ro;
