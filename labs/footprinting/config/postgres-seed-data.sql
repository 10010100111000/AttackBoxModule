CREATE TABLE audit_marker (id integer PRIMARY KEY, marker text NOT NULL);
INSERT INTO audit_marker (id, marker) VALUES (1, 'TTP{footprinting_postgres_7a2f1c}');
GRANT SELECT ON audit_marker TO admin;
