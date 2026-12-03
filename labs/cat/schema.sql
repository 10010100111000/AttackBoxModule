CREATE TABLE users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL
);
CREATE TABLE cats (
    cat_id INTEGER PRIMARY KEY AUTOINCREMENT,
    cat_name TEXT NOT NULL,
    age INTEGER NOT NULL,
    birthdate TEXT NOT NULL,
    weight TEXT NOT NULL,
    photo_path TEXT NOT NULL,
    owner_username TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE accepted_cats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL
);

INSERT INTO users(username,email,password) VALUES
('axel','axel2017@gmail.com','d1bbba3670feb9435c9841e46e60ee2f'),
('rosa','rosamendoza485@gmail.com','ac369922d560f17d6eeb8b2c7dec498c'),
('robert','robertcervantes2000@gmail.com','42846631708f69c00ec0c0a8aa4a92ad'),
('fabian','fabian@cat.test','39e153e825c4a3d314a0dc7f7475ddbe'),
('jerryson','jerrysonC343@gmail.com','781593e060f8d065cd7281c5ec5b4b86'),
('larry','larryP5656@gmail.com','1b6dce240bbfbc0905a664ad199e18f8'),
('royer','royer.royer2323@gmail.com','c598f6b844a36fa7836fba0835f1f6'),
('peter','peterCC456@gmail.com','e41ccefa439fc454f7eadbf1f139ed8a'),
('angel','angel234g@gmail.com','24a8ec003ac2e1b3c5953a6f95f8f565'),
('jobert','jobert2020@gmail.com','88e4dceccd48820cf77b5cf6c08698ad'),
('0xdf','0xdf@cat.htb','465e929fc1e0853025faad58fc8cb47d');

INSERT INTO cats(cat_name,age,birthdate,weight,photo_path,owner_username)
VALUES('Misti',3,'2021-01-01','4.20','img/cat1.jpg','rosa');

INSERT INTO accepted_cats(name) VALUES('Misti');
INSERT INTO accepted_cats(name) VALUES('Nixie');
INSERT INTO accepted_cats(name) VALUES('JohnCuack');
