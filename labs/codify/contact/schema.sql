CREATE TABLE IF NOT EXISTS tickets (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT,
  topic TEXT,
  description TEXT,
  status TEXT
);
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT UNIQUE,
  password TEXT
);
INSERT OR IGNORE INTO tickets (id, name, topic, description, status)
VALUES (1, 'Tom Hanks', 'Need networking modules', 'I think it would be better if you can implement a way to handle network-based stuff. Would help me out a lot. Thanks!', 'open');
INSERT OR IGNORE INTO tickets (id, name, topic, description, status)
VALUES (2, 'Joe Williams', 'Local setup?', 'I use this site lot of the time. Is it possible to set this up locally? Like instead of coming to this site, can I download this and set it up in my own computer? A feature like that would be nice.', 'open');
INSERT OR IGNORE INTO users (id, username, password)
VALUES (3, 'joshua', '$2a$12$SOn8Pf6z8fO/nVsNbAAequ/P6vLRJJl7gCUEiYBU2iLHn4G/p/Zw2');
