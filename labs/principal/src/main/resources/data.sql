INSERT INTO employees (username, display_name, email, department, title, location, note)
SELECT 'admin', 'Platform Administrator', 'admin@principal.corp', 'IT Security', 'Platform Administrator', 'New York', 'Owner of identity and security configuration'
WHERE NOT EXISTS (SELECT 1 FROM employees WHERE username = 'admin');

INSERT INTO employees (username, display_name, email, department, title, location, note)
SELECT 'analyst', 'Alex Morgan', 'alex.morgan@principal.corp', 'Operations', 'Security Analyst', 'New York', 'Reviews platform access and operational alerts'
WHERE NOT EXISTS (SELECT 1 FROM employees WHERE username = 'analyst');

INSERT INTO employees (username, display_name, email, department, title, location, note)
SELECT 'manager', 'Jordan Lee', 'jordan.lee@principal.corp', 'Operations', 'Operations Manager', 'New York', 'Coordinates the operations team'
WHERE NOT EXISTS (SELECT 1 FROM employees WHERE username = 'manager');

INSERT INTO employees (username, display_name, email, department, title, location, note)
SELECT 'sarah', 'Sarah Chen', 'sarah.chen@principal.corp', 'Engineering', 'Platform Engineer', 'Boston', 'Maintains internal application services'
WHERE NOT EXISTS (SELECT 1 FROM employees WHERE username = 'sarah');

INSERT INTO employees (username, display_name, email, department, title, location, note)
SELECT 'michael', 'Michael Ortiz', 'michael.ortiz@principal.corp', 'Engineering', 'Site Reliability Engineer', 'Boston', 'Owns service health and release automation'
WHERE NOT EXISTS (SELECT 1 FROM employees WHERE username = 'michael');

INSERT INTO employees (username, display_name, email, department, title, location, note)
SELECT 'jlee', 'Jamie Patel', 'jamie.patel@principal.corp', 'Finance', 'Financial Systems Analyst', 'Chicago', 'Maintains finance reporting integrations'
WHERE NOT EXISTS (SELECT 1 FROM employees WHERE username = 'jlee');

INSERT INTO employees (username, display_name, email, department, title, location, note)
SELECT 'svc-deploy', 'Deployment Service', 'svc-deploy@principal.corp', 'DevOps', 'Automation Account', 'Internal', 'Service account for automated deployments via SSH certificate auth.'
WHERE NOT EXISTS (SELECT 1 FROM employees WHERE username = 'svc-deploy');

INSERT INTO employees (username, display_name, email, department, title, location, note)
SELECT 'auditor', 'Taylor Brooks', 'auditor@principal.corp', 'IT Security', 'Compliance Auditor', 'New York', 'Performs quarterly access reviews'
WHERE NOT EXISTS (SELECT 1 FROM employees WHERE username = 'auditor');

UPDATE employees SET account_role = 'admin' WHERE username = 'admin';
UPDATE employees SET account_role = 'employee' WHERE username = 'analyst';
UPDATE employees SET account_role = 'manager' WHERE username = 'manager';
UPDATE employees SET account_role = 'employee' WHERE username IN ('sarah', 'michael', 'jlee', 'auditor');
UPDATE employees SET account_role = 'deployer',
    note = 'Service account for automated deployments via SSH certificate auth.'
WHERE username = 'svc-deploy';

INSERT INTO announcements (id, title, body, published_on)
SELECT 1, 'Quarterly access review', 'Department owners should review active application access and report stale assignments to IT Security.', DATE '2026-12-01'
WHERE NOT EXISTS (SELECT 1 FROM announcements WHERE id = 1);

INSERT INTO announcements (id, title, body, published_on)
SELECT 2, 'Platform maintenance window', 'The identity service will receive routine maintenance. Existing sessions may be renewed after the change.', DATE '2026-11-24'
WHERE NOT EXISTS (SELECT 1 FROM announcements WHERE id = 2);

INSERT INTO announcements (id, title, body, published_on)
SELECT 3, 'New employee directory', 'The employee directory now includes department and service ownership information for approved managers.', DATE '2026-11-18'
WHERE NOT EXISTS (SELECT 1 FROM announcements WHERE id = 3);

INSERT INTO security_audit_records (id, title, classification, details, status, owner)
SELECT 'SEC-2026-041', 'Identity signing and encryption review', 'INTERNAL', 'Review the identity service key lifecycle and confirm that administrator-only configuration is restricted to the platform security team.', 'ACTION_REQUIRED', 'IT Security'
WHERE NOT EXISTS (SELECT 1 FROM security_audit_records WHERE id = 'SEC-2026-041');
