#!/usr/bin/env python3
"""Verify player-created business state survives a target container restart."""
from __future__ import annotations

import sys

sys.path.insert(0, "/var/www/HackNet")

import django
django.setup()

from SocialNetwork.models import ContactLink, SocialArticle, SocialComment, SocialMessage, SocialUser


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


alice = SocialUser.objects.get(email="smoke-alice@trytopwn.test")
bob = SocialUser.objects.get(email="smoke-bob@trytopwn.test")
require(alice.pk == 27 and alice.username == "smoke-alice-updated", "Alice's profile changes did not survive restart")
require(bob.pk == 28, "Bob's account did not survive restart")

player_post = SocialArticle.objects.get(pk=27)
require(
    player_post.author_id == bob.pk
    and player_post.text == "A normal workflow post from the smoke test.",
    "The player-created post did not survive restart",
)
require(
    SocialComment.objects.filter(
        post_id=player_post.pk,
        author_id=alice.pk,
        text="A contact-only comment from the smoke test.",
    ).exists(),
    "The player-created comment did not survive restart",
)
require(
    SocialMessage.objects.filter(
        sender_id=alice.pk,
        recipient_id=bob.pk,
        text="A private message from the smoke test.",
    ).exists(),
    "The player-created private message did not survive restart",
)
require(
    ContactLink.objects.filter(user_id=alice.pk, contact_id=bob.pk).exists()
    and ContactLink.objects.filter(user_id=bob.pk, contact_id=alice.pk).exists(),
    "The accepted player contact relationship did not survive restart",
)
require(
    SocialArticle.objects.get(pk=23).likes.filter(pk=alice.pk).exists(),
    "The player's original Post #23 like was reset during restart",
)

print("PASS: player profile, post, comment, private message, accepted contacts and Post #23 like persist across restart")
