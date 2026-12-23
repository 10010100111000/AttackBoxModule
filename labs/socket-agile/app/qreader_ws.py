from __future__ import annotations

import asyncio
import json
import sqlite3

import websockets

DB_PATH = "/var/lib/qreader/qreader.db"


async def handle(websocket, path):
    if path not in ("/version", "/update"):
        await websocket.send(json.dumps({"error": "Unknown endpoint"}))
        return

    try:
        payload = json.loads(await websocket.recv())
        version = str(payload.get("version", ""))

        if path == "/update":
            await websocket.send(json.dumps({"message": "You have the latest version installed!"}))
            return

        # The version value is intentionally interpolated into the original
        # four-column SQLite query. The web page's version check uses this same
        # endpoint, so the request can be observed in a browser proxy.
        query = (
            'SELECT id, version, released_date, downloads '
            f'FROM versions WHERE version = "{version}"'
        )
        with sqlite3.connect(DB_PATH) as db:
            db.row_factory = sqlite3.Row
            row = db.execute(query).fetchone()

        if row is None:
            response = {"message": "Invalid version!"}
        else:
            response = {"message": dict(row)}
        await websocket.send(json.dumps(response))
    except Exception as exc:
        await websocket.send(json.dumps({"error": str(exc)}))


async def main():
    async with websockets.serve(handle, "0.0.0.0", 5789, max_size=1024 * 1024):
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
