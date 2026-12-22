CREATE TABLE IF NOT EXISTS users (
 id SERIAL PRIMARY KEY,
 username VARCHAR(64) UNIQUE NOT NULL,
 password VARCHAR(255) NOT NULL,
 email VARCHAR(255) NOT NULL,
 activation_code VARCHAR(64) NOT NULL,
 is_activated BOOLEAN NOT NULL DEFAULT FALSE,
 is_admin BOOLEAN NOT NULL DEFAULT FALSE,
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS exercises (
 id SERIAL PRIMARY KEY,
 title VARCHAR(160) NOT NULL,
 body TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS comments (
 id SERIAL PRIMARY KEY,
 user_id INTEGER REFERENCES users(id),
 exercise_id INTEGER REFERENCES exercises(id),
 body TEXT NOT NULL,
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO broscience;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO broscience;
INSERT INTO exercises(title,body) SELECT 'Building a stronger foundation','A practical guide to progressive overload and recovery.' WHERE NOT EXISTS (SELECT 1 FROM exercises);
INSERT INTO exercises(title,body) SELECT 'Training consistency','Consistency, sleep and nutrition matter as much as the workout.' WHERE NOT EXISTS (SELECT 1 FROM exercises WHERE title='Training consistency');
