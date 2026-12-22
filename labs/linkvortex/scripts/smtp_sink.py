#!/usr/bin/env python3
import asyncio

async def handle(reader, writer):
    async def send(line):
        writer.write((line + "\r\n").encode())
        await writer.drain()

    await send("220 linkvortex local mail sink")
    try:
        while True:
            line = await reader.readline()
            if not line:
                break
            command = line.decode(errors="replace").strip()
            upper = command.upper()
            if upper.startswith("EHLO") or upper.startswith("HELO"):
                await send("250-linkvortex")
                await send("250 SIZE 1048576")
            elif upper.startswith("MAIL FROM") or upper.startswith("RCPT TO"):
                await send("250 accepted")
            elif upper == "DATA":
                await send("354 end with <CRLF>.<CRLF>")
                size = 0
                while True:
                    data_line = await reader.readline()
                    if not data_line or data_line in (b".\r\n", b".\n"):
                        break
                    size += len(data_line)
                    if size > 1048576:
                        await send("552 message too large")
                        break
                await send("250 queued")
            elif upper == "RSET":
                await send("250 reset")
            elif upper == "NOOP":
                await send("250 ok")
            elif upper == "QUIT":
                await send("221 bye")
                break
            else:
                await send("250 ok")
    finally:
        writer.close()
        await writer.wait_closed()

async def main():
    server = await asyncio.start_server(handle, "127.0.0.1", 2525)
    async with server:
        await server.serve_forever()

if __name__ == "__main__":
    asyncio.run(main())
