const sqlite3 = require("/app/node_modules/sqlite3").verbose();

const db = new sqlite3.Database("/app/database.sqlite");
db.get(
  "SELECT id FROM users WHERE email = ?",
  ["admin@armaxis.ttp"],
  (error, row) => {
    db.close();
    if (error || !row) {
      process.exit(1);
    }
    process.exit(0);
  }
);
