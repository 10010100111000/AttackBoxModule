const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const db = require("../db");
const manifest = JSON.parse(fs.readFileSync(path.join(__dirname, "../flags/releases/0.1.0.json"), "utf8"));

function count(table) {
  return db.prepare(`SELECT COUNT(*) AS count FROM ${table}`).get().count;
}

assert.equal(count("teams"), 2, "two teams must be pre-seeded");
assert.equal(count("users"), 4, "four users must be pre-seeded");
assert.equal(count("projects"), 2, "two projects must be pre-seeded");
assert.equal(count("tasks"), 3, "three tasks must be pre-seeded");
assert.equal(count("announcements"), 2, "two public announcements must be pre-seeded");
assert.equal(count("notifications"), 2, "two notifications must be pre-seeded");
assert.equal(count("files"), 2, "two team file records must be pre-seeded");
assert.equal(count("webhooks"), 1, "one webhook record must be pre-seeded");

const brokenProjectRefs = db.prepare(`
  SELECT COUNT(*) AS count FROM projects p
  LEFT JOIN teams t ON t.id=p.team_id
  LEFT JOIN users u ON u.id=p.owner_id
  WHERE t.id IS NULL OR u.id IS NULL OR u.team_id != p.team_id
`).get().count;
assert.equal(brokenProjectRefs, 0, "project owners and teams must be consistent");

const brokenTaskRefs = db.prepare(`
  SELECT COUNT(*) AS count FROM tasks t
  LEFT JOIN projects p ON p.id=t.project_id
  LEFT JOIN users u ON u.id=t.assignee_id
  WHERE p.id IS NULL OR (t.assignee_id IS NOT NULL AND u.id IS NULL)
`).get().count;
assert.equal(brokenTaskRefs, 0, "task project/assignee relationships must be valid");

const flag = manifest.flags.cors_origin;
assert.ok(flag && flag.startsWith("TTP{"), "release manifest must contain the active CORS Flag");
const privateNote = db.prepare("SELECT note FROM private_notes WHERE user_id=3").get();
assert.ok(privateNote && privateNote.note.includes(flag), "the CORS Flag must be in the seeded employee private note");

const emptyAllowed = ["audit_events", "password_resets"];
for (const table of emptyAllowed) assert.ok(count(table) >= 0, `${table} is allowed to start empty`);

console.log("HeaderLab seed acceptance passed (Flag value redacted).");
db.close();
