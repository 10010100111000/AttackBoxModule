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
    css = requests.get(BASE + "/static/style.css", headers={"Host": HOST}, timeout=15)
    require(css.status_code == 200 and "profile-head" in css.text, "Static CSS did not load")

    alice = session()
    bob = session()
    register(alice, "smoke-alice@trytopwn.test", "smoke-alice", "Smoke-Alice-Password")
    register(bob, "smoke-bob@trytopwn.test", "smoke-bob", "Smoke-Bob-Password")
    login(alice, "smoke-alice@trytopwn.test", "Smoke-Alice-Password")
    login(bob, "smoke-bob@trytopwn.test", "Smoke-Bob-Password")

    profile = bob.get(BASE + "/profile", allow_redirects=True, timeout=15)
    match = re.search(r"/profile/(\d+)", profile.url)
    require(match is not None, "Profile redirect did not resolve")
    bob_id = int(match.group(1))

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
    conversation = alice.get(BASE + f"/messages/{bob_id}", timeout=15)
    require("private message from the smoke test" in conversation.text, "Private message was not persisted")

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
    require(edited.status_code == 302, "Profile update failed")
    updated_profile = alice.get(BASE + edited.headers["Location"], timeout=15)
    require("/media/avatars/" in updated_profile.text, "Uploaded profile image was not stored and displayed")
    search = alice.get(BASE + "/search", params={"q": "smoke-bob"}, timeout=15)
    require(search.status_code == 200 and "smoke-bob" in search.text, "Profile search failed")

    liked = alice.post(
        BASE + "/like/1",
        data={"csrfmiddlewaretoken": alice.cookies.get("csrftoken")},
        headers={"Referer": f"http://{HOST}/explore", "X-Requested-With": "XMLHttpRequest"},
        timeout=15,
    )
    require(liked.status_code == 200 and liked.json().get("liked") is True, "Like action failed")
    likes = alice.get(BASE + "/likes/1", timeout=15)
    require(likes.status_code == 200 and "likes-review-item" in likes.text, "Likes panel did not render")

    explore = alice.get(BASE + "/explore", timeout=15)
    require(explore.status_code == 200 and "Explore" in explore.text, "Explore feed failed")
    print("PASS: public pages, static assets, registration, login, profiles, posts, search, contacts, comments, messaging, likes and Explore")


if __name__ == "__main__":
    main()
