#!/usr/bin/env python3
"""Normal-business HTTP smoke tests for the HackNet social application."""
from __future__ import annotations

import os
import re
import struct
import zlib

import requests

BASE = os.environ.get("HACKNET_BASE", "http://127.0.0.1:18080").rstrip("/")
HOST = "hacknet.trytopwn.test"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def session() -> requests.Session:
    client = requests.Session()
    client.headers.update({"Host": HOST, "User-Agent": "TryToPwn-HackNet-Smoke/1.0"})
    return client


def token(client: requests.Session, path: str) -> str:
    response = client.get(BASE + path, timeout=15)
    require(response.status_code == 200, f"GET {path}: {response.status_code}")
    value = client.cookies.get("csrftoken")
    require(bool(value), f"Missing CSRF cookie on {path}")
    return value


def register(client: requests.Session, email: str, username: str, password: str) -> None:
    value = token(client, "/register")
    response = client.post(
        BASE + "/register",
        data={"csrfmiddlewaretoken": value, "email": email, "username": username, "password": password},
        headers={"Referer": f"http://{HOST}/register"},
        timeout=15,
    )
    require(response.status_code == 200 and "User created" in response.text, "Registration did not complete")


def login(client: requests.Session, email: str, password: str) -> None:
    value = token(client, "/login")
    response = client.post(
        BASE + "/login",
        data={"csrfmiddlewaretoken": value, "email": email, "password": password},
        headers={"Referer": f"http://{HOST}/login"},
        allow_redirects=False,
        timeout=15,
    )
    require(response.status_code == 302 and response.headers.get("Location") == "/profile", "Login did not complete")


def post(client: requests.Session, path: str, data: dict[str, str]) -> requests.Response:
    value = client.cookies.get("csrftoken")
    require(bool(value), f"Missing CSRF cookie before POST {path}")
    return client.post(
        BASE + path,
        data={"csrfmiddlewaretoken": value, **data},
        headers={"Referer": f"http://{HOST}{path}"},
        allow_redirects=False,
        timeout=15,
    )


def png_1x1() -> bytes:
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(b"\x00\xff\x00\x00\xff"))
        + chunk(b"IEND", b"")
    )


def main() -> None:
    home = requests.get(BASE + "/", headers={"Host": HOST}, timeout=15)
    require(home.status_code == 200 and "Create an account" in home.text, "Public home page is not functional")
    anonymous = requests.Session()
    anonymous_search = anonymous.get(BASE + "/search", headers={"Host": HOST}, allow_redirects=False, timeout=15)
    require(anonymous_search.status_code == 302 and anonymous_search.headers.get("Location") == "/", "Private search did not redirect anonymous visitors to the home page")
    css = requests.get(BASE + "/static/style.css", headers={"Host": HOST}, timeout=15)
    require(css.status_code == 200 and "profile-head" in css.text, "Static CSS did not load")
    icon = requests.get(BASE + "/static/icon.png", headers={"Host": HOST}, timeout=15)
    require(icon.status_code == 200 and icon.headers.get("Content-Type", "").startswith("image/png") and icon.content.startswith(b"\x89PNG"), "Original static icon route did not serve a PNG")
    static_listing = requests.get(BASE + "/static/", headers={"Host": HOST}, timeout=15)
    require(static_listing.status_code == 403, "Static directory listing should remain disabled")
    admin_url = requests.get(BASE + "/admin/", headers={"Host": HOST}, timeout=15)
    require(admin_url.status_code == 404, "Django admin URL should not be exposed")
    admin_css = requests.get(BASE + "/static/admin/css/base.css", headers={"Host": HOST}, timeout=15)
    require(admin_css.status_code == 200 and len(admin_css.content) > 1000, "Django admin static assets were not collected")
    jquery_js = requests.get(BASE + "/static/jquery-3.7.1.min.js", headers={"Host": HOST}, timeout=15)
    require(jquery_js.status_code == 200 and b"jQuery v3.7.1" in jquery_js.content[:200], "Pinned jQuery 3.7.1 asset did not load")

    alice = session()
    bob = session()
    register(alice, "smoke-alice@trytopwn.test", "smoke-alice", "0xdf")
    register(bob, "smoke-bob@trytopwn.test", "smoke-bob", "0xdf2")
    login(alice, "smoke-alice@trytopwn.test", "0xdf")
    login(bob, "smoke-bob@trytopwn.test", "0xdf2")

    mikey_profile = alice.get(BASE + "/profile/18", timeout=15)
    require(mikey_profile.status_code == 200 and "moderation_note" not in mikey_profile.text, "The private moderation note leaked through the normal profile page")

    post23_before = alice.get(BASE + "/likes/23", timeout=15)
    require(post23_before.status_code == 200 and 'title="backdoor_bandit"' in post23_before.text and post23_before.text.count("likes-review-item") == 1, "The original post #23 Mikey-only likes relationship was not preserved")
    post23_like = alice.post(
        BASE + "/like/23",
        data={"csrfmiddlewaretoken": alice.cookies.get("csrftoken")},
        headers={"Referer": f"http://{HOST}/explore", "X-Requested-With": "XMLHttpRequest"},
        timeout=15,
    )
    require(post23_like.status_code == 200 and post23_like.json().get("liked") is True, "Like action on the original Mikey post failed")
    post23_after = alice.get(BASE + "/likes/23", timeout=15)
    require('title="backdoor_bandit"' in post23_after.text and 'title="smoke-alice"' in post23_after.text, "The post #23 likes panel did not include Mikey and the current player")

    alice_profile = alice.get(BASE + "/profile", allow_redirects=True, timeout=15)
    alice_match = re.search(r"/profile/(\d+)", alice_profile.url)
    require(alice_match is not None and int(alice_match.group(1)) == 27, "First player account did not receive the expected post-seed ID")
    alice_hidden_from_bob = bob.get(BASE + "/profile/27", allow_redirects=False, timeout=15)
    require(alice_hidden_from_bob.status_code == 404, "New player profiles should start hidden from other users")
    missing_profile = alice.get(BASE + "/profile/999999", timeout=15)
    require(missing_profile.status_code == 404 and "Not Found" in missing_profile.text, "Missing profile did not use Django's default 404 response")
    profile = bob.get(BASE + "/profile", allow_redirects=True, timeout=15)
    match = re.search(r"/profile/(\d+)", profile.url)
    require(match is not None and int(match.group(1)) == 28, "Second player profile ID did not follow the seeded account range")
    bob_id = int(match.group(1))
    bob_hidden_from_alice = alice.get(BASE + f"/profile/{bob_id}", allow_redirects=False, timeout=15)
    require(bob_hidden_from_alice.status_code == 404, "A newly registered profile was visible before being unhidden")
    bob_visibility = bob.post(
        BASE + "/profile/edit",
        data={
            "csrfmiddlewaretoken": token(bob, "/profile/edit"),
            "email": "smoke-bob@trytopwn.test",
            "username": "smoke-bob",
            "about": "A public community profile.",
            "is_public": "on",
            "is_hidden": "off",
        },
        headers={"Referer": f"http://{HOST}/profile/edit"},
        allow_redirects=False,
        timeout=15,
    )
    require(bob_visibility.status_code == 302, "Profile visibility update failed")
    visible_profile = alice.get(BASE + f"/profile/{bob_id}", timeout=15)
    require(visible_profile.status_code == 200 and "smoke-bob" in visible_profile.text, "Unhidden profile was not accessible")

    created = bob.post(
        BASE + "/post",
        data={"csrfmiddlewaretoken": token(bob, "/post"), "text": "A normal workflow post from the smoke test."},
        headers={"Referer": f"http://{HOST}/post"},
        allow_redirects=False,
        timeout=15,
    )
    require(created.status_code == 302, "Post creation failed")
    profile_page = bob.get(BASE + f"/profile/{bob_id}", timeout=15)
    post_match = re.search(r'data-post-id="(\d+)"', profile_page.text)
    require(post_match is not None and "normal workflow post" in profile_page.text, "Published post was not displayed")
    post_id = int(post_match.group(1))

    # Explore is cached for 60 seconds, but each authenticated session must
    # receive its own personalized like state. Prime Bob's cache before Alice
    # likes his public post, then ensure neither session receives the other's HTML.
    bob_explore = bob.get(BASE + "/explore", timeout=15)
    bob_post_card = re.search(
        rf'<article[^>]*data-post-id="{post_id}".*?</article>', bob_explore.text, re.DOTALL
    )
    require(bob_post_card is not None and "♡ Like" in bob_post_card.group(0),
            "Bob's public post was missing or incorrectly marked liked in his own Explore feed")
    first_explore = alice.get(BASE + "/explore", timeout=15)
    require("Live security news" in first_explore.text, "Explore news panel is missing")
    alice_post_card = re.search(
        rf'<article[^>]*data-post-id="{post_id}".*?</article>', first_explore.text, re.DOTALL
    )
    require(alice_post_card is not None and "♡ Like" in alice_post_card.group(0),
            "Alice could not see Bob's public post before liking it")
    alice_like = alice.post(
        BASE + f"/like/{post_id}",
        data={"csrfmiddlewaretoken": alice.cookies.get("csrftoken")},
        headers={"Referer": f"http://{HOST}/explore", "X-Requested-With": "XMLHttpRequest"},
        timeout=15,
    )
    require(alice_like.status_code == 200 and alice_like.json().get("liked") is True,
            "Alice could not like Bob's public post")
    alice_explore_after_like = alice.get(BASE + "/explore", timeout=15)
    alice_post_after_like = re.search(
        rf'<article[^>]*data-post-id="{post_id}".*?</article>',
        alice_explore_after_like.text, re.DOTALL
    )
    require(alice_post_after_like is not None and "♥ Liked" in alice_post_after_like.group(0),
            "Alice's Explore cache did not reflect her own like state")
    bob_explore_again = bob.get(BASE + "/explore", timeout=15)
    bob_post_again = re.search(
        rf'<article[^>]*data-post-id="{post_id}".*?</article>', bob_explore_again.text, re.DOTALL
    )
    require(bob_post_again is not None and "♡ Like" in bob_post_again.group(0)
            and "♥ Liked" not in bob_post_again.group(0),
            "Explore cache leaked Alice's personalized like state into Bob's session")
    require(
        "Live feed is temporarily unavailable." in first_explore.text
        or re.search(r'href="https?://[^"]+" target="_blank"', first_explore.text) is not None,
        "Explore news panel did not render RSS entries or its unavailable state",
    )
    seed_feed = alice.get(BASE + "/explore", params={"keyword": "Fault injection attacks"}, timeout=15)
    post10_card = re.search(r'<article[^>]*data-post-id="10".*?</article>', seed_feed.text, re.DOTALL)
    require(
        post10_card is not None
        and 'id="comments-10" hidden' in seed_feed.text
        and 'class="text-button comments-toggle"' in seed_feed.text
        and '$(".comments-toggle").on("click"' in seed_feed.text,
        "Explore comments are not initially collapsed behind the expand control",
    )
    require(
        post10_card is not None
        and 'href="/profile/9"' in post10_card.group(0)
        and "glitch" in post10_card.group(0)
        and "Feb 10, 2025 · 20:09" in post10_card.group(0),
        "Post #10 is not authored by Glitch at the original reference timestamp",
    )
    seed_likes = alice.get(BASE + "/likes/10", timeout=15)
    post10_users = ("hexhunter", "shadowcaster", "blackhat_wolf", "glitch", "codebreaker", "shadowmancer", "whitehat", "brute_force", "shadowwalker")
    require(
        seed_likes.status_code == 200
        and all(f'title="{name}"' in seed_likes.text for name in post10_users)
        and 'title="backdoor_bandit"' not in seed_likes.text,
        "Post #10 does not match the original nine-user likes set",
    )
    page_one = alice.get(BASE + "/explore", params={"page": 1}, timeout=15)
    page_two = alice.get(BASE + "/explore", params={"page": 2}, timeout=15)
    page_three = alice.get(BASE + "/explore", params={"page": 3}, timeout=15)
    seeded_texts = re.findall(
        r'<p class="post-text">(.*?)</p>',
        page_one.text + page_two.text + page_three.text,
        re.DOTALL,
    )
    require(len(set(seeded_texts)) == 27, "The three Explore pages do not contain 26 original seed posts plus the player post")
    post14_likes = alice.get(BASE + "/likes/14", timeout=15)
    post14_users = ("hexhunter", "rootbreaker", "netninja", "shadowmancer", "stealth_hawk", "virus_viper", "brute_force")
    require(all(f'title="{name}"' in post14_likes.text for name in post14_users), "Post #14 does not match the reference likes set")
    post15_likes = alice.get(BASE + "/likes/15", timeout=15)
    post15_users = ("hexhunter", "rootbreaker", "zero_day", "shadowcaster", "blackhat_wolf", "bytebandit", "glitch", "phreaker", "codebreaker", "netninja", "packetpirate", "darkseeker", "trojanhorse", "exploit_wizard", "whitehat", "deepdive", "virus_viper", "brute_force", "shadowwalker")
    require(all(f'title="{name}"' in post15_likes.text for name in post15_users) and 'title="backdoor_bandit"' not in post15_likes.text, "Post #15 does not match the published likes dataset")
    mikey_posts = []
    for post_number in range(1, 27):
        result = alice.get(BASE + f"/likes/{post_number}", timeout=15)
        if 'title="backdoor_bandit"' in result.text:
            mikey_posts.append(post_number)
    require(mikey_posts == [23], "Mikey must be the sole seeded account discoverable through Post #23 likes")

    blocked_comment = post(alice, f"/comment/{post_id}", {"text": "This comment must be blocked before contact acceptance."})
    require(blocked_comment.status_code == 302, "Comment endpoint did not redirect a non-contact")
    blocked_message = post(alice, f"/messages/{bob_id}", {"text": "This message must be blocked before contact acceptance."})
    require(blocked_message.status_code == 302 and blocked_message.headers.get("Location") == "/contacts", "Private messaging was not restricted to accepted contacts")

    requested = post(alice, f"/contacts/request/{bob_id}", {})
    require(requested.status_code == 302, "Contact request failed")
    contacts_page = bob.get(BASE + "/contacts", timeout=15)
    request_match = re.search(r'action="/contacts/accept/(\d+)"', contacts_page.text)
    require(request_match is not None, "Incoming contact request was not displayed")
    accepted = post(bob, f"/contacts/accept/{request_match.group(1)}", {})
    require(accepted.status_code == 302, "Contact acceptance failed")

    comment = post(alice, f"/comment/{post_id}", {"text": "A contact-only comment from the smoke test."})
    require(comment.status_code == 302, "Comment submission failed")
    message = post(alice, f"/messages/{bob_id}", {"text": "A private message from the smoke test."})
    require(message.status_code == 302, "Private message submission failed")
    inbox = alice.get(BASE + "/messages", timeout=15)
    require("smoke-bob" in inbox.text and "private message from the smoke test" in inbox.text, "Messages inbox did not show the latest conversation")
    bob_inbox = bob.get(BASE + "/messages", timeout=15)
    require("smoke-alice" in bob_inbox.text and "1</span>" in bob_inbox.text, "Messages inbox did not show the sender and unread counter")
    conversation = alice.get(BASE + f"/messages/{bob_id}", timeout=15)
    require("private message from the smoke test" in conversation.text, "Private message was not persisted")

    empty_upload_edit = alice.post(
        BASE + "/profile/edit",
        data={
            "csrfmiddlewaretoken": token(alice, "/profile/edit"),
            "email": "",
            "username": "smoke-alice-updated",
            "about": "Profile updates persist.",
            "is_public": "on",
        },
        files={"picture": ("", b"", "application/octet-stream")},
        headers={"Referer": f"http://{HOST}/profile/edit"},
        allow_redirects=False,
        timeout=15,
    )
    require(empty_upload_edit.status_code == 302, "An empty multipart image field blocked a normal profile update")
    edited = alice.post(
        BASE + "/profile/edit",
        data={
            "csrfmiddlewaretoken": token(alice, "/profile/edit"),
            "email": "smoke-alice@trytopwn.test",
            "username": "smoke-alice-updated",
            "about": "Profile updates persist.",
            "is_public": "on",
        },
        files={"picture": ("profile.png", png_1x1(), "image/png")},
        headers={"Referer": f"http://{HOST}/profile/edit"},
        allow_redirects=False,
        timeout=15,
    )
    require(edited.status_code == 302, "Profile update with a real image failed")
    updated_profile = alice.get(BASE + edited.headers["Location"], timeout=15)
    require("/media/avatars/" in updated_profile.text, "Uploaded profile image was not stored and displayed")
    search = alice.get(BASE + "/search", params={"q": "smoke-bob"}, timeout=15)
    require(search.status_code == 200 and "smoke-bob" in search.text, "Profile search failed")

    private_search = alice.get(BASE + "/search", params={"q": "codebreaker"}, timeout=15)
    require(private_search.status_code == 200 and "No matching profiles." in private_search.text, "A non-public seeded profile appeared in search")
    hidden_search = bob.get(BASE + "/search", params={"q": "smoke-alice-updated"}, timeout=15)
    require(hidden_search.status_code == 200 and "No matching profiles." in hidden_search.text, "A hidden player profile appeared in search")

    liked = alice.post(
        BASE + "/like/10",
        data={"csrfmiddlewaretoken": alice.cookies.get("csrftoken")},
        headers={"Referer": f"http://{HOST}/explore", "X-Requested-With": "XMLHttpRequest"},
        timeout=15,
    )
    require(liked.status_code == 200 and liked.json().get("liked") is True, "Like action failed")
    likes = alice.get(BASE + "/likes/10", timeout=15)
    require(
        likes.status_code == 200
        and "likes-review-item" in likes.text
        and 'title="hexhunter"' in likes.text
        and 'title="smoke-alice-updated"' in likes.text,
        "Likes panel did not render the seeded account and the hidden current player account to its owner",
    )
    other_view_likes = bob.get(BASE + "/likes/10", timeout=15)
    require(
        other_view_likes.status_code == 200 and 'title="smoke-alice-updated"' not in other_view_likes.text,
        "A hidden account was exposed in another user's likes panel",
    )
    unliked = alice.post(
        BASE + "/like/10",
        data={"csrfmiddlewaretoken": alice.cookies.get("csrftoken")},
        headers={"Referer": f"http://{HOST}/explore", "X-Requested-With": "XMLHttpRequest"},
        timeout=15,
    )
    require(unliked.status_code == 200 and unliked.json().get("liked") is False, "Unlike action failed")

    explore = alice.get(BASE + "/explore", timeout=15)
    require(explore.status_code == 200 and "Explore" in explore.text, "Explore feed failed")
    logged_out = bob.get(BASE + "/logout", allow_redirects=False, timeout=15)
    require(logged_out.status_code == 302 and logged_out.headers.get("Location") == "/", "GET logout did not return to the public home page")
    protected_after_logout = bob.get(BASE + "/explore", allow_redirects=False, timeout=15)
    require(protected_after_logout.status_code == 302 and protected_after_logout.headers.get("Location") == "/", "Logout did not clear the session")
    print("PASS: public pages, auth redirects, registration, login/logout, profiles, empty and real image uploads, posts, search visibility, contacts, comments, messaging, likes/unlikes and the seeded Post #23 Mikey foothold")


if __name__ == "__main__":
    main()
