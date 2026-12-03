#!/usr/bin/env python3
from pathlib import Path


def patch(path, needle, replacement, marker, label):
    source = path.read_text(encoding="utf-8")
    if marker in source:
        print(label + " already patched")
        return
    if needle not in source:
        raise SystemExit("osTicket v1.14.1 source changed; refusing to patch " + str(path))
    path.write_text(source.replace(needle, replacement, 1), encoding="utf-8")
    print(label + " patched")


root = Path("/var/www/osticket")
patch(
    root / "open.php",
    """    echo Format::viewableImages(
        $ticket->replaceVars(
            $page->getLocalBody()
        ),
        ['type' => 'P']
    );""",
    """    echo Format::viewableImages(
        $ticket->replaceVars(
            $page->getLocalBody()
        ),
        ['type' => 'P']
    );
    echo '<p class="ticket-reply-address">Reply address: <strong>' .
        Format::htmlchars($ticket->getNumber().'@delivery.trytopwn.test') .
        '</strong></p>';""",
    "ticket-reply-address",
    "ticket reply alias confirmation",
)
installer = root / "setup/inc/class.installer.php"
if installer.exists():
    patch(
        installer,
        "'helpdesk_title'=>$vars['name']",
        "'helpdesk_title'=>$vars['name'],\n            'client_verify_email'=>0",
        "'client_verify_email'=>0",
        "guest ticket status access",
    )
else:
    installed_config = root / "include/ost-config.php"
    if not installed_config.is_file() or "OSTINSTALLED" not in installed_config.read_text(encoding="utf-8"):
        raise SystemExit("osTicket installer source is missing before a completed installation")
    print("guest ticket status access already applied; native installer was removed after installation")
