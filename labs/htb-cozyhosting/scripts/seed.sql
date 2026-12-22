CREATE TABLE IF NOT EXISTS users (
    name VARCHAR(80) PRIMARY KEY,
    password VARCHAR(120) NOT NULL,
    role VARCHAR(32) NOT NULL
);

INSERT INTO users (name, password, role) VALUES
    ('kanderson', '$2a$10$E/Vcd9ecflmPudWeLSEIv.cvK6QjxjWlWXpij1NVNV3Mm6eH58zim', 'User'),
    ('admin', '$2a$10$SpKYdHLB0FOaT7n3x72wtuS0yR8uqqbNNpIPjUb2MZib3H9kVO8dm', 'Admin')
ON CONFLICT (name) DO UPDATE
SET password = EXCLUDED.password, role = EXCLUDED.role;

CREATE TABLE IF NOT EXISTS hosts (
    id BIGSERIAL PRIMARY KEY,
    hostname VARCHAR(255) NOT NULL UNIQUE,
    username VARCHAR(80) NOT NULL,
    status VARCHAR(32) NOT NULL DEFAULT 'Pending',
    maintenance_note TEXT NOT NULL DEFAULT '',
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO hosts (hostname, username, status, maintenance_note)
VALUES (
    'patch-node-01',
    'deploy',
    'Scheduled',
    'Routine patch window approved. Release verification reference: TTP{cozyweb4r7m2q5xk}'
)
ON CONFLICT (hostname) DO UPDATE
SET username = EXCLUDED.username,
    status = EXCLUDED.status,
    maintenance_note = EXCLUDED.maintenance_note;
