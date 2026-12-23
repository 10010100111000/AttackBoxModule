CREATE TABLE users (
    username TEXT PRIMARY KEY NOT NULL,
    password TEXT NOT NULL
);

CREATE TABLE images (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    url TEXT NOT NULL,
    original TEXT NOT NULL,
    username TEXT NOT NULL
);

INSERT INTO users (username, password)
VALUES ('emily', 'abigchonkyboi123');
