import fs from "fs/promises";
import path from "path";

export default async function download(req, res) {
  if (req.method !== "GET") {
    res.setHeader("Allow", "GET");
    return res.status(405).end("Method not allowed");
  }

  const requested = typeof req.query.example === "string" ? req.query.example : "";
  if (!requested) {
    return res.status(400).json({ error: "An example name is required." });
  }

  // Faithful vulnerable behavior: no canonical-path containment check.
  const filename = path.join(process.cwd(), "public/examples", requested);
  try {
    const contents = await fs.readFile(filename);
    res.setHeader("Content-Type", "application/octet-stream");
    res.setHeader("Content-Disposition", "attachment; filename=\"" + path.basename(filename) + "\"");
    return res.status(200).send(contents);
  } catch (error) {
    if (error && error.code === "ENOENT") {
      return res.status(404).json({ error: "The requested example was not found." });
    }
    return res.status(500).json({ error: "The example could not be read." });
  }
}
