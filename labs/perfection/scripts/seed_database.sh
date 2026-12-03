#!/usr/bin/env bash
set -euo pipefail

db=/home/susan/Migration/pupilpath_credentials.db
mkdir -p /home/susan/Migration
rm -f "$db"

sqlite3 "$db" <<'SQL'
CREATE TABLE users (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  password TEXT NOT NULL
);
INSERT INTO users (id, name, password) VALUES
  (1, 'Susan Miller', '2b96b949abbb894d56d64834aacda2639da29531519c423c76a4b89078f9e932'),
  (2, 'Tina Smith', 'dd560928c97354e3c22972554c81901b74ad1b35f726a11654b78cd6fd8cec57'),
  (3, 'Harry Tyler', 'd33a689526d49d32a01986ef5a1a3d2afc0aaee48978f06139779904af7a6393'),
  (4, 'David Lawrence', 'ff7aedd2f4512ee1848a3e18f86c4450c1c76f5c6e27cd8b0dc05557b344b87a'),
  (5, 'Stephen Locke', '154a38b253b4e08cba818ff65eb4413f20518655950b9a39964c18d7737d9bb8');
SQL

chown -R root:root /home/susan/Migration
chmod 0755 /home/susan/Migration
chmod 0644 "$db"
