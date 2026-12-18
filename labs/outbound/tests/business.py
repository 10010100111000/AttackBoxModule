#!/usr/bin/env python3
"""Player-facing Roundcube business checks used by the Outbound CI attacker."""

from __future__ import annotations

import argparse
from playwright.sync_api import sync_playwright


def login(page, base_url: str, username: str, password: str) -> None:
    page.goto(base_url, wait_until="domcontentloaded")
    page.locator('input[name="_user"]').wait_for(state="visible", timeout=20000)
    page.locator('input[name="_user"]').fill(username)
    page.locator('input[name="_pass"]').fill(password)
    page.locator('button[type="submit"], input[type="submit"]').first.click()
    # Tyler starts with an empty mailbox, so the message list is intentionally hidden.
    page.locator("#taskmenu a.compose").wait_for(state="visible", timeout=30000)


def read_message(page, subject: str) -> str:
    row = page.locator("#messagelist tr.message").filter(has_text=subject).first
    row.wait_for(state="visible", timeout=30000)
    row.click()
    frame = page.frame_locator("#messagecontframe")
    frame.locator("body").wait_for(state="visible", timeout=30000)
    page.wait_for_function(
        "() => { const frame = document.querySelector('#messagecontframe'); "
        "return !!(frame && frame.contentDocument && frame.contentDocument.body "
        "&& frame.contentDocument.body.innerText.trim().length); }",
        timeout=30000,
    )
    return frame.locator("body").inner_text(timeout=30000)


def verify_identity_edit_roundtrip(page) -> None:
    page.locator("#taskmenu a.settings").click()
    page.locator("#settingstabidentities a").click()
    row = page.locator("#identities-table tr[id^='rcmrow']").first
    row.wait_for(state="visible", timeout=30000)
    row.click()
    frame = page.frame_locator("#preferences-frame")

    organization = frame.locator('input[name="_organization"]')
    organization.wait_for(state="visible", timeout=30000)
    original = organization.input_value()
    changed = "Outbound Support QA"
    organization.fill(changed)
    frame.locator("button.submit").click()
    page.wait_for_function(
        "() => { const frame = document.querySelector('#preferences-frame'); "
        "return !!(frame && frame.contentDocument && "
        "frame.contentDocument.querySelector('input[name=\"_organization\"]') "
        "&& frame.contentDocument.querySelector('input[name=\"_organization\"]').value "
        "=== 'Outbound Support QA'); }",
        timeout=30000,
    )

    # Reopen the identity record from the list to prove the value was persisted.
    page.locator("#settingstabidentities a").click()
    row = page.locator("#identities-table tr[id^='rcmrow']").first
    row.wait_for(state="visible", timeout=30000)
    row.click()
    organization = frame.locator('input[name="_organization"]')
    organization.wait_for(state="visible", timeout=30000)
    assert organization.input_value() == changed

    # Restore the original value so the acceptance run leaves no QA mutation behind.
    organization.fill(original)
    frame.locator("button.submit").click()
    page.wait_for_function(
        "() => { const frame = document.querySelector('#preferences-frame'); "
        "return !!(frame && frame.contentDocument && "
        "frame.contentDocument.querySelector('input[name=\"_organization\"]') "
        "&& frame.contentDocument.querySelector('input[name=\"_organization\"]').value "
        "!== 'Outbound Support QA'); }",
        timeout=30000,
    )


def read_jacob_mailbox(base_url: str, password: str) -> dict[str, str]:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        login(page, base_url, "jacob", password)
        # Jacob has the seeded default identity used by the application scenario.
        verify_identity_edit_roundtrip(page)
        page.locator("#taskmenu a.mail").click()
        page.wait_for_function(
            "() => document.querySelectorAll('#messagelist tr.message').length >= 3",
            timeout=30000,
        )

        # Exercise real mailbox search and confirm that it narrows the message list.
        search = page.locator("#mailsearchform")
        search.fill("SSH credential rotation")
        search.press("Enter")
        ssh_row = page.locator("#messagelist tr.message").filter(has_text="SSH credential rotation").first
        ssh_row.wait_for(state="visible", timeout=30000)
        assert page.locator("#messagelist tr.message").count() == 1
        search.fill("")
        search.press("Enter")
        page.wait_for_function(
            "() => document.querySelectorAll('#messagelist tr.message').length >= 3",
            timeout=30000,
        )

        smoke_row = page.locator("#messagelist tr.message").filter(has_text="Outbound SMTP smoke")
        messages = {
            "ssh": read_message(page, "SSH credential rotation"),
            "mail": read_message(page, "Mailbox migration audit receipt"),
            "approval": read_message(page, "Log access approved"),
            "smoke": read_message(page, "Outbound SMTP smoke") if smoke_row.count() else "",
        }
        browser.close()
        return messages


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", required=True)
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        login(page, args.base_url, "tyler", "LhKL1o9Nm3X2")
        assert "Outbound Mail" in page.title() or page.locator("#taskmenu a.compose").is_visible()

        # A reload must retain the authenticated session.
        page.reload(wait_until="domcontentloaded")
        page.locator("#taskmenu a.compose").wait_for(state="visible", timeout=30000)

        # Exercise the real Roundcube compose form and Postfix SMTP submission.
        page.locator("#taskmenu a.compose").click()
        page.locator("#_to").wait_for(state="visible", timeout=20000)
        page.locator("#_to").fill("jacob@outbound.test")
        page.locator("#compose-subject").fill("Outbound SMTP smoke")
        page.locator("#composebody").fill("This message confirms that Roundcube can submit mail through SMTP.")
        page.locator("button.send").click()
        page.wait_for_function(
            "() => document.body.innerText.includes('Message sent successfully.')",
            timeout=30000,
        )

        # The submitted message must also be present in the sender's Sent folder.
        sent_folder = page.locator("#mailboxlist a").filter(has_text="Sent").first
        sent_folder.wait_for(state="visible", timeout=30000)
        sent_folder.click()
        page.locator("#messagelist tr.message").filter(has_text="Outbound SMTP smoke").wait_for(
            state="visible", timeout=30000
        )
        browser.close()

    messages = read_jacob_mailbox(args.base_url, "595mO8DmwGeD")
    smoke_text = " ".join(messages["smoke"].split())
    assert "confirms that Roundcube can submit mail through SMTP" in smoke_text, repr(messages["smoke"][:500])
    print("Outbound initial Webmail login and session persistence: PASS")
    print("Outbound Roundcube identity settings save/reload: PASS")
    print("Outbound mailbox search: PASS")
    print("Outbound Sent folder and SMTP -> Dovecot IMAP delivery: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
