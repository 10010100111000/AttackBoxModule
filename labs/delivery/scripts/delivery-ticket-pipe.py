#!/usr/bin/env python3
"""Postfix pipe transport for per-ticket Delivery reply aliases.

The message is processed by osTicket's own api/pipe.php. This adapter only
resolves the ticket alias and applies the standard [#ticket-number] and
ticket-owner sender metadata required by osTicket's native mail parser.
"""
from __future__ import annotations

import re
import subprocess
import sys
from email import policy
from email.parser import BytesParser

import pymysql

ALIAS_RE = re.compile(r"^([0-9]+)@delivery\.trytopwn\.test$", re.IGNORECASE)
SUPPORT_ADDRESS = "support@delivery.trytopwn.test"
OSTICKET_PIPE = "/var/www/osticket/api/pipe.php"
DB = {
    "host": "127.0.0.1",
    "user": "osticket_router",
    "password": "TicketRouterReadOnly-2021",
    "database": "osticket",
    "charset": "utf8mb4",
    "connect_timeout": 5,
}


def fail(message: str) -> int:
    print("[delivery-ticket-pipe] " + message, file=sys.stderr)
    return 1


def main() -> int:
    if len(sys.argv) != 2:
        return fail("expected exactly one envelope recipient")
    match = ALIAS_RE.fullmatch(sys.argv[1])
    if not match:
        return fail("recipient is not a recognized ticket alias")
    number = match.group(1)

    try:
        connection = pymysql.connect(**DB)
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT t.number, ue.address
                    FROM ost_ticket AS t
                    JOIN ost_user AS u ON u.id = t.user_id
                    JOIN ost_user_email AS ue ON ue.id = u.default_email_id
                    WHERE t.number = %s
                    LIMIT 1
                    """,
                    (number,),
                )
                row = cursor.fetchone()
        finally:
            connection.close()
    except Exception as exc:
        return fail("ticket lookup failed: " + type(exc).__name__)

    if not row or not row[1]:
        return fail("ticket alias did not resolve to an existing ticket owner")

    ticket_number, owner_email = row
    raw = sys.stdin.buffer.read()
    if not raw:
        return fail("received an empty message")

    try:
        message = BytesParser(policy=policy.default).parsebytes(raw)
        subject = str(message.get("Subject", "[No Subject]"))
        message["X-Delivery-Ticket-Alias"] = sys.argv[1]
        if "From" in message:
            message.replace_header("From", owner_email)
        else:
            message["From"] = owner_email
        if "To" in message:
            message.replace_header("To", SUPPORT_ADDRESS)
        else:
            message["To"] = SUPPORT_ADDRESS
        if not re.search(r"\[#?%s\]" % re.escape(str(ticket_number)), subject):
            message.replace_header("Subject", "[#%s] %s" % (ticket_number, subject))
        payload = message.as_bytes(policy=policy.SMTP)
    except Exception as exc:
        return fail("message normalization failed: " + type(exc).__name__)

    result = subprocess.run(
        ["/usr/bin/php", "-q", OSTICKET_PIPE],
        input=payload,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=45,
        check=False,
    )
    if result.returncode:
        return fail("osTicket native pipe rejected the message (exit %d)" % result.returncode)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
