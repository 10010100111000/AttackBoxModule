#!/usr/bin/env python3
"""Desktop Chromium acceptance for HackNet's real Django social-network UI."""
import os
import re
import struct
import zlib
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

BASE = os.environ.get("HACKNET_BASE", "http://hacknet.trytopwn.test").rstrip("/")
ARTIFACTS = Path("artifacts")
ARTIFACTS.mkdir(exist_ok=True)

ALICE_EMAIL = "browser-review-alice@trytopwn.test"
ALICE_USERNAME = "browser-review-alice"
BOB_EMAIL = "browser-review-bob@trytopwn.test"
BOB_USERNAME = "browser-review-bob"
PASSWORD = "BrowserReview!2026"
POST_TEXT = "Browser review: a real community note from Alice."
COMMENT_TEXT = "Browser review: a contact-only comment on Alice's own post."
MESSAGE_TEXT = "Browser review: private messaging works between accepted contacts."


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def create_png(path):
    def chunk(kind, data):
        return (
            struct.pack(">I", len(data))
            + kind
            + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        )

    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(b"\x00\xff\x00\x00\xff"))
        + chunk(b"IEND", b"")
    )
    path.write_bytes(png)


def register(page, email, username):
    page.goto(BASE + "/register", wait_until="networkidle")
    expect(page.get_by_role("heading", name="Create your account")).to_be_visible()
    page.locator('input[name="email"]').fill(email)
    page.locator('input[name="username"]').fill(username)
    page.locator('input[name="password"]').fill(PASSWORD)
    page.get_by_role("button", name="Create account", exact=True).click()
    expect(page.get_by_text("User created. You can now sign in.", exact=True)).to_be_visible()
    page.screenshot(path=str(ARTIFACTS / f"hacknet-register-{username}.png"), full_page=True)


def login(page, email):
    page.goto(BASE + "/login", wait_until="networkidle")
    expect(page.get_by_role("heading", name="Sign in", exact=True)).to_be_visible()
    page.locator('input[name="email"]').fill(email)
    page.locator('input[name="password"]').fill(PASSWORD)
    page.get_by_role("button", name="Sign in", exact=True).click()
    page.wait_for_url(re.compile(r".*/profile/\d+$"), timeout=15000)
    expect(page.locator("nav").get_by_role("link", name="Explore", exact=True)).to_be_visible()


def profile_id(page):
    match = re.search(r"/profile/(\d+)$", page.url)
    require(match is not None, "Profile route did not include a user ID")
    return int(match.group(1))


def make_profile_public(page, username, about, picture_path=None):
    page.goto(BASE + "/profile/edit", wait_until="networkidle")
    expect(page.get_by_role("heading", name="Edit your profile")).to_be_visible()
    page.locator('input[name="username"]').fill(username)
    page.locator('input[name="about"]').fill(about) if page.locator('input[name="about"]').count() else page.locator('textarea[name="about"]').fill(about)
    page.locator('input[name="is_public"]').check()
    page.locator('input[type="checkbox"][name="is_hidden"]').uncheck()
    if picture_path:
        page.locator('input[name="picture"]').set_input_files(str(picture_path))
    page.get_by_role("button", name="Save changes", exact=True).click()
    expect(page.get_by_text("Profile updated.", exact=True)).to_be_visible()


def main():
    avatar_path = ARTIFACTS / "hacknet-browser-avatar.png"
    create_png(avatar_path)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        alice_context = browser.new_context(viewport={"width": 1440, "height": 1000})
        alice = alice_context.new_page()
        alice_errors = []
        alice.on("pageerror", lambda error: alice_errors.append(str(error)))

        bob_context = None
        bob = None
        bob_errors = []

        try:
            # Public landing page, local assets and primary navigation.
            response = alice.goto(BASE + "/", wait_until="networkidle", timeout=30000)
            require(response is not None and response.status == 200, "Landing page did not load")
            require(alice.title() == "HackNet Social · Home", "Landing title is incorrect")
            expect(alice.get_by_role("heading", name=re.compile("Share what you discover"))).to_be_visible()
            expect(alice.get_by_role("link", name="Create an account", exact=True)).to_be_visible()
            expect(alice.locator("nav").get_by_role("link", name="Sign in", exact=True)).to_be_visible()
            for asset in ("/static/style.css", "/static/jquery-3.7.1.min.js", "/static/icon.png"):
                asset_response = alice.request.get(BASE + asset)
                require(asset_response.status == 200, f"Local asset failed: {asset}")
            css = alice.request.get(BASE + "/static/style.css")
            require("profile-head" in css.text(), "Local stylesheet content is incomplete")
            page_links = alice.locator("a[href='#']")
            require(page_links.count() == 0, "Landing page contains a dead placeholder link")
            alice.screenshot(path=str(ARTIFACTS / "hacknet-home-desktop.png"), full_page=True)

            # Registration, duplicate feedback, invalid login and valid login.
            alice.get_by_role("link", name="Create an account", exact=True).click()
            require(alice.url.endswith("/register"), "Landing registration CTA is broken")
            register(alice, ALICE_EMAIL, ALICE_USERNAME)

            alice.goto(BASE + "/register", wait_until="networkidle")
            alice.locator('input[name="email"]').fill(ALICE_EMAIL)
            alice.locator('input[name="username"]').fill(ALICE_USERNAME)
            alice.locator('input[name="password"]').fill(PASSWORD)
            alice.get_by_role("button", name="Create account", exact=True).click()
            expect(alice.get_by_text("User exists. Choose a different email and username.", exact=True)).to_be_visible()
            alice.screenshot(path=str(ARTIFACTS / "hacknet-register-error-desktop.png"), full_page=True)

            alice.locator(".form-foot a").click()
            require(alice.url.endswith("/login"), "Register-to-login navigation is broken")
            alice.locator('input[name="email"]').fill(ALICE_EMAIL)
            alice.locator('input[name="password"]').fill("incorrect-password")
            alice.get_by_role("button", name="Sign in", exact=True).click()
            expect(alice.get_by_text("The email or password was not accepted.", exact=True)).to_be_visible()
            alice.screenshot(path=str(ARTIFACTS / "hacknet-login-error-desktop.png"), full_page=True)

            alice.locator('input[name="email"]').fill(ALICE_EMAIL)
            alice.locator('input[name="password"]').fill(PASSWORD)
            alice.get_by_role("button", name="Sign in", exact=True).click()
            alice.wait_for_url(re.compile(r".*/profile/\d+$"), timeout=15000)
            alice_id = profile_id(alice)
            require(alice_id >= 29, "Alice's browser account unexpectedly overlaps the seeded or smoke accounts")
            expect(alice.get_by_role("heading", name=ALICE_USERNAME)).to_be_visible()
            expect(alice.locator("nav").get_by_role("button", name="Sign out")).to_be_visible()
            alice.screenshot(path=str(ARTIFACTS / "hacknet-profile-hidden-default-desktop.png"), full_page=True)

            # Profile editing, visibility controls and a real ImageField upload.
            make_profile_public(alice, ALICE_USERNAME, "A desktop browser reviewer in the HackNet community.", avatar_path)
            alice_id = profile_id(alice)
            profile_avatar = alice.locator(".profile-head img.avatar")
            expect(profile_avatar).to_be_visible()
            profile_avatar.wait_for(state="visible")
            avatar_src = profile_avatar.get_attribute("src") or ""
            avatar_url = avatar_src if avatar_src.startswith("http") else BASE + avatar_src
            avatar_response = alice.request.get(avatar_url, timeout=15000)
            avatar_content_type = avatar_response.headers.get("content-type", "")
            avatar_debug = (
                f"page_url={alice.url}\\n"
                f"avatar_src={avatar_src}\\n"
                f"avatar_status={avatar_response.status}\\n"
                f"avatar_content_type={avatar_content_type}\\n"
                f"avatar_bytes={len(avatar_response.body())}\\n"
            )
            (ARTIFACTS / "hacknet-avatar-upload-debug.txt").write_text(avatar_debug, encoding="utf-8")
            alice.wait_for_load_state("networkidle", timeout=15000)
            require("/media/avatars/" in avatar_src,
                    "Uploaded avatar was not persisted to the ImageField: " + avatar_debug)
            require(avatar_response.status == 200 and avatar_content_type.startswith("image/"),
                    "Uploaded avatar media URL did not return an image: " + avatar_debug)
            avatar_state = profile_avatar.evaluate(
                "(node) => ({complete: node.complete, naturalWidth: node.naturalWidth, naturalHeight: node.naturalHeight})"
            )
            require(avatar_state["complete"] and avatar_state["naturalWidth"] > 0,
                    "Uploaded profile image did not render: " + avatar_debug + repr(avatar_state))
            alice.screenshot(path=str(ARTIFACTS / "hacknet-profile-edit-result-desktop.png"), full_page=True)

            # Publish a post and exercise the real Explore, search, like and comment UI.
            alice.get_by_role("link", name="New post", exact=True).click()
            expect(alice.get_by_role("heading", name="Write a post")).to_be_visible()
            alice.locator('textarea[name="text"]').fill(POST_TEXT)
            alice.get_by_role("button", name="Publish post", exact=True).click()
            expect(alice.get_by_text("Your post is now visible in Explore.", exact=True)).to_be_visible()
            alice.screenshot(path=str(ARTIFACTS / "hacknet-post-create-desktop.png"), full_page=True)

            alice.get_by_role("link", name="Explore", exact=True).click()
            expect(alice.get_by_role("heading", name="Explore", exact=True)).to_be_visible()
            expect(alice.get_by_text("Live security news", exact=True)).to_be_visible()
            require(alice.locator('link[href="/static/style.css"]').count() == 1,
                    "Explore did not include the shared local stylesheet")
            explore_search = alice.locator("form.search-bar")
            explore_search.locator('input[name="keyword"]').fill(POST_TEXT)
            explore_search.get_by_role("button", name="Search", exact=True).click()
            post_card = alice.locator("article.post-card").filter(has_text=POST_TEXT)
            expect(post_card).to_be_visible()
            post_id = int(post_card.get_attribute("data-post-id"))
            like_button = post_card.locator(".like-button")
            expect(like_button).to_have_text("♡ Like")
            like_button.click()
            expect(like_button).to_have_text("♥ Liked")
            post_card.locator(".likes-toggle").click()
            expect(alice.locator(f"#likes-{post_id} img[title='{ALICE_USERNAME}']")).to_be_visible()
            comments_toggle = post_card.locator(".comments-toggle")
            expect(comments_toggle).to_have_attribute("aria-expanded", "false")
            comments_toggle.click()
            comment_panel = alice.locator(f"#comments-{post_id}")
            expect(comment_panel).to_be_visible()
            comment_panel.locator('input[name="text"]').fill(COMMENT_TEXT)
            comment_panel.get_by_role("button", name="Send", exact=True).click()
            expect(alice.get_by_text("Comment added.", exact=True)).to_be_visible()
            # Comment submission redirects to the unfiltered feed; reapply
            # the post search so pagination does not hide the target card.
            explore_search = alice.locator("form.search-bar")
            # Use a case-insensitive equivalent search to get a fresh URL cache
            # entry after the comment POST; the existing query is intentionally cached.
            explore_search.locator('input[name="keyword"]').fill(POST_TEXT.lower())
            explore_search.get_by_role("button", name="Search", exact=True).click()
            post_card = alice.locator("article.post-card").filter(has_text=POST_TEXT)
            post_card.locator(".comments-toggle").click()
            expect(alice.locator(f"#comments-{post_id}").get_by_text(COMMENT_TEXT, exact=False)).to_be_visible()
            alice.screenshot(path=str(ARTIFACTS / "hacknet-explore-post-like-comments-desktop.png"), full_page=True)

            # Search must return a public, unhidden profile and matching posts.
            alice.get_by_role("link", name="Search", exact=True).click()
            expect(alice.get_by_role("heading", name="Search the network")).to_be_visible()
            alice.locator('input[name="q"]').fill(ALICE_USERNAME)
            alice.get_by_role("button", name="Search", exact=True).click()
            expect(alice.locator(".person-card").filter(has_text=ALICE_USERNAME)).to_be_visible()
            alice.screenshot(path=str(ARTIFACTS / "hacknet-search-alice-desktop.png"), full_page=True)

            # A second browser context represents another user and keeps its
            # authentication cookie isolated from Alice's session.
            bob_context = browser.new_context(viewport={"width": 1440, "height": 1000})
            bob = bob_context.new_page()
            bob.on("pageerror", lambda error: bob_errors.append(str(error)))
            bob.goto(BASE + "/", wait_until="networkidle")
            bob.get_by_role("link", name="Create an account", exact=True).click()
            register(bob, BOB_EMAIL, BOB_USERNAME)
            login(bob, BOB_EMAIL)
            bob_id = profile_id(bob)
            require(bob_id == alice_id + 1, "Bob's browser account ID did not follow Alice's")
            bob.screenshot(path=str(ARTIFACTS / "hacknet-bob-hidden-default-desktop.png"), full_page=True)

            # Hidden-by-default profiles are not visible to another member.
            hidden_response = alice.goto(BASE + f"/profile/{bob_id}", wait_until="networkidle")
            require(hidden_response is not None and hidden_response.status == 404,
                    "A hidden Bob profile was visible to Alice")
            bob.goto(BASE + "/profile/edit", wait_until="networkidle")
            bob.locator('input[name="username"]').fill(BOB_USERNAME)
            bob.locator('textarea[name="about"]').fill("A public HackNet researcher profile.")
            bob.locator('input[name="is_public"]').check()
            bob.locator('input[type="checkbox"][name="is_hidden"]').uncheck()
            bob.get_by_role("button", name="Save changes", exact=True).click()
            expect(bob.get_by_text("Profile updated.", exact=True)).to_be_visible()
            bob_id = profile_id(bob)

            # Search now discovers Bob and Alice can request a contact.
            alice.goto(BASE + "/search", wait_until="networkidle")
            alice.locator('input[name="q"]').fill(BOB_USERNAME)
            alice.get_by_role("button", name="Search", exact=True).click()
            expect(alice.locator(".person-card").filter(has_text=BOB_USERNAME)).to_be_visible()
            alice.goto(BASE + f"/profile/{bob_id}", wait_until="networkidle")
            expect(alice.get_by_role("button", name="Request contact", exact=True)).to_be_visible()
            alice.get_by_role("button", name="Request contact", exact=True).click()
            expect(alice.get_by_text("Contact request sent.", exact=True)).to_be_visible()
            alice.screenshot(path=str(ARTIFACTS / "hacknet-contact-request-desktop.png"), full_page=True)

            # Bob accepts the request; both users gain a real contact link.
            bob.goto(BASE + "/contacts", wait_until="networkidle")
            expect(bob.get_by_role("heading", name="Contacts", exact=True)).to_be_visible()
            incoming = bob.locator(".contact-row").filter(has_text=ALICE_USERNAME)
            expect(incoming).to_be_visible()
            incoming.get_by_role("button", name="Accept", exact=True).click()
            expect(bob.get_by_text(f"You and {ALICE_USERNAME} are now contacts.", exact=True)).to_be_visible()
            expect(bob.locator(".people-grid").get_by_text(ALICE_USERNAME, exact=True)).to_be_visible()
            bob.screenshot(path=str(ARTIFACTS / "hacknet-contacts-accepted-desktop.png"), full_page=True)

            # Accepted contacts can open a private conversation and see unread state.
            alice.goto(BASE + f"/profile/{bob_id}", wait_until="networkidle")
            expect(alice.get_by_role("link", name="Message", exact=True)).to_be_visible()
            alice.get_by_role("link", name="Message", exact=True).click()
            require(alice.url.endswith(f"/messages/{bob_id}"), "Message action did not open Bob's conversation")
            alice.locator('textarea[name="text"]').fill(MESSAGE_TEXT)
            alice.get_by_role("button", name="Send message", exact=True).click()
            expect(alice.get_by_text(MESSAGE_TEXT, exact=True)).to_be_visible()
            alice.screenshot(path=str(ARTIFACTS / "hacknet-conversation-alice-desktop.png"), full_page=True)

            bob.goto(BASE + "/messages", wait_until="networkidle")
            inbox_row = bob.locator(f'a.inbox-row[href="/messages/{alice_id}"]')
            expect(inbox_row).to_be_visible()
            expect(inbox_row.locator(".unread-count")).to_have_text("1")
            bob.screenshot(path=str(ARTIFACTS / "hacknet-inbox-unread-desktop.png"), full_page=True)
            inbox_row.click()
            expect(bob.get_by_text(MESSAGE_TEXT, exact=True)).to_be_visible()
            bob.goto(BASE + "/messages", wait_until="networkidle")
            expect(bob.locator(f'a.inbox-row[href="/messages/{alice_id}"] .unread-count')).to_have_count(0)
            bob.screenshot(path=str(ARTIFACTS / "hacknet-inbox-read-desktop.png"), full_page=True)

            # Sign-out removes the session; protected routes return to the landing page.
            alice.locator("form.inline-form button.nav-button").click()
            alice.wait_for_url(BASE + "/", timeout=15000)
            alice.goto(BASE + "/explore", wait_until="networkidle")
            require(alice.url == BASE + "/", "Explore remained accessible after sign-out")
            expect(alice.get_by_role("link", name="Create an account", exact=True)).to_be_visible()
            alice.screenshot(path=str(ARTIFACTS / "hacknet-logout-desktop.png"), full_page=True)

            require(not alice_errors, "Alice browser errors: " + "; ".join(alice_errors))
            require(not bob_errors, "Bob browser errors: " + "; ".join(bob_errors))
            print("PASS: desktop landing/assets, registration/duplicate/login, profile privacy/edit/image upload, post creation, Explore, likes, comments, search, contact request/acceptance, private messaging/unread state, logout and access control")
        finally:
            if bob_context:
                bob_context.close()
            alice_context.close()
            browser.close()


if __name__ == "__main__":
    main()
