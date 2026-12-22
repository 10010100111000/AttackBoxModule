CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(64) UNIQUE NOT NULL,
    password CHAR(32) NOT NULL,
    email VARCHAR(255) NOT NULL,
    activation_code CHAR(32) NOT NULL,
    is_activated BOOLEAN NOT NULL DEFAULT FALSE,
    is_admin BOOLEAN NOT NULL DEFAULT FALSE,
    date_created TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS exercises (
    id SERIAL PRIMARY KEY,
    author_id INTEGER NOT NULL REFERENCES users(id),
    title VARCHAR(160) NOT NULL,
    image VARCHAR(255) NOT NULL DEFAULT 'bench.png',
    content TEXT NOT NULL,
    date_created TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS comments (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    exercise_id INTEGER NOT NULL REFERENCES exercises(id),
    comment TEXT NOT NULL,
    is_private BOOLEAN NOT NULL DEFAULT FALSE,
    date_created TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

INSERT INTO users (id, username, password, email, activation_code, is_activated, is_admin)
VALUES
(1, 'administrator', '15657792073e8a843d4f91fc403454e1', 'administrator@broscience.trytopwn.test', 'OjYUyL9R4NpM9LOFP0T4Q4NUQ9PNpLHf', TRUE, TRUE),
(2, 'bill', '13edad4932da9dbb57d9cd15b66ed104', 'bill@broscience.trytopwn.test', 'WLHPyj7NDRx10BYHRJPPgnRAYlMPTkp4', TRUE, FALSE),
(3, 'michael', 'bd3dad50e2d578ecba87d5fa15ca5f85', 'michael@broscience.trytopwn.test', 'zgXkcmKip9J5MwJjt8SZt5datKVri9n3', TRUE, FALSE),
(4, 'john', 'a7eed23a7be6fe0d765197b1027453fe', 'john@broscience.trytopwn.test', 'oGKsaSbjocXb3jwmnx5CmQLEjwZwESt6', TRUE, FALSE),
(5, 'dmytro', '5d15340bded5b9395d5d14b9c21bc82b', 'dmytro@broscience.trytopwn.test', '43p9iHX6cWjr9YhaUNtWxEBNtpneNMYm', TRUE, FALSE)
ON CONFLICT (username) DO NOTHING;

INSERT INTO exercises (id, author_id, title, image, content)
SELECT 1, 1, 'Building a stronger foundation', 'bench.png',
       'A good training plan starts with consistent movement, sensible progression and enough recovery. Focus on technique before adding weight.'
WHERE NOT EXISTS (SELECT 1 FROM exercises WHERE id = 1);
INSERT INTO exercises (id, author_id, title, image, content)
SELECT 2, 2, 'The basics of progressive overload', 'bench.png',
       'Progress does not need to happen every session. Track your work, keep the movements controlled and increase the challenge when your form is stable.'
WHERE NOT EXISTS (SELECT 1 FROM exercises WHERE id = 2);
INSERT INTO exercises (id, author_id, title, image, content)
SELECT 3, 3, 'Recovery is part of the programme', 'bench.png',
       'Sleep, nutrition and rest days support the work you do in the gym. A sustainable routine is more useful than a short burst of effort.'
WHERE NOT EXISTS (SELECT 1 FROM exercises WHERE id = 3);
INSERT INTO exercises (id, author_id, title, image, content)
SELECT 4, 4, 'Keep a useful training journal', 'bench.png',
       'Record the exercise, sets, repetitions and how the session felt. Notes make it easier to spot trends and adjust a plan.'
WHERE NOT EXISTS (SELECT 1 FROM exercises WHERE id = 4);

INSERT INTO comments (user_id, exercise_id, comment, is_private)
SELECT 2, 1, 'Keeping a consistent log helped me improve my form.', FALSE
WHERE NOT EXISTS (SELECT 1 FROM comments WHERE user_id = 2 AND exercise_id = 1 AND is_private = FALSE);
INSERT INTO comments (user_id, exercise_id, comment, is_private)
SELECT 1, 1, :'web_flag', TRUE
WHERE NOT EXISTS (SELECT 1 FROM comments WHERE is_private = TRUE AND comment = :'web_flag');

SELECT setval(pg_get_serial_sequence('users', 'id'), GREATEST((SELECT MAX(id) FROM users), 1));
SELECT setval(pg_get_serial_sequence('exercises', 'id'), GREATEST((SELECT MAX(id) FROM exercises), 1));
SELECT setval(pg_get_serial_sequence('comments', 'id'), GREATEST((SELECT MAX(id) FROM comments), 1));

GRANT SELECT, INSERT, UPDATE, DELETE ON users, exercises, comments TO dbuser;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO dbuser;
