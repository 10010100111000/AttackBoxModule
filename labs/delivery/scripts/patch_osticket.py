#!/usr/bin/env python3
from pathlib import Path

path = Path("/var/www/osticket/open.php")
source = path.read_text(encoding="utf-8")
needle = """    echo Format::viewableImages(
        $ticket->replaceVars(
            $page->getLocalBody()
        ),
        ['type' => 'P']
    );"""
replacement = needle + """
    echo '<p class="ticket-reply-address">Reply address: <strong>' .
        Format::htmlchars($ticket->getNumber().'@delivery.trytopwn.test') .
        '</strong></p>';"""
if "ticket-reply-address" not in source:
    if needle not in source:
        raise SystemExit("osTicket v1.14.1 confirmation rendering changed; refusing to patch an unknown source")
    path.write_text(source.replace(needle, replacement, 1), encoding="utf-8")
print("osTicket confirmation displays the generated per-ticket reply alias")
