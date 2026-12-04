#!/usr/bin/env python3
"""Verify the restored original HackNet SQL seed through Django's real models."""
from __future__ import annotations

import sys

sys.path.insert(0, "/var/www/HackNet")

import django
django.setup()

from django.db import connection
from SocialNetwork.models import ContactLink, SocialArticle, SocialComment, SocialMessage, SocialUser


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


expected_users = {
    1: "cyberghost",
    2: "hexhunter",
    3: "rootbreaker",
    4: "zero_day",
    5: "cryptoraven",
    6: "shadowcaster",
    7: "blackhat_wolf",
    8: "bytebandit",
    9: "glitch",
    10: "datadive",
    11: "phreaker",
    12: "codebreaker",
    13: "netninja",
    14: "packetpirate",
    15: "darkseeker",
    16: "shadowmancer",
    17: "trojanhorse",
    18: "backdoor_bandit",
    19: "exploit_wizard",
    20: "stealth_hawk",
    21: "whitehat",
    22: "deepdive",
    23: "virus_viper",
    24: "brute_force",
    25: "shadowwalker",
}
users = list(SocialUser.objects.order_by("pk"))
require({user.pk: user.username for user in users} == expected_users, "Original SocialUser IDs/names differ from the SQL reference")
mikey = SocialUser.objects.get(pk=18)
require(
    mikey.email == "mikey@hacknet.trytopwn.test"
    and mikey.username == "backdoor_bandit"
    and not mikey.is_public
    and not mikey.is_hidden
    and mikey.two_fa
    and mikey.moderation_note == sys.argv[1],
    "Mikey account or Web checkpoint marker does not match the expected seed",
)

articles = list(SocialArticle.objects.order_by("pk"))
require([article.pk for article in articles] == list(range(1, 27)), "The original 26 SocialArticle rows are not present")
require(sum(article.likes_number for article in articles) == 187, "The original 187 SocialArticle likes rows are not present")
for article in articles:
    require(
        article.likes_number == article.likes.count(),
        f"Post {article.pk} likes_number does not match its many-to-many relation",
    )
    require(
        article.comments_number == article.comments.count(),
        f"Post {article.pk} comments_number does not match its comment rows",
    )

def check_post(post_id: int, author_id: int, liker_ids: set[int], comment_count: int) -> None:
    article = SocialArticle.objects.get(pk=post_id)
    require(article.author_id == author_id, f"Post {post_id} author differs from the SQL reference")
    require(set(article.likes.values_list("pk", flat=True)) == liker_ids, f"Post {post_id} likes differ from the SQL reference")
    require(article.comments.count() == comment_count, f"Post {post_id} comments differ from the SQL reference")

check_post(10, 9, {2, 6, 7, 9, 12, 16, 21, 24, 25}, 0)
check_post(14, 13, {2, 3, 13, 16, 20, 23, 24}, 0)
check_post(15, 14, {2, 3, 4, 6, 7, 8, 9, 11, 12, 13, 14, 15, 17, 19, 21, 22, 23, 24, 25}, 3)
check_post(19, 18, set(), 0)
check_post(20, 18, set(), 0)
check_post(22, 21, {1, 3, 4, 5, 8, 10, 11, 13, 15, 17, 19, 21, 23, 24}, 2)
check_post(23, 22, {18}, 0)
check_post(26, 24, {6, 11, 14, 16, 21, 23}, 2)
require(
    list(SocialComment.objects.order_by("pk").values_list("pk", flat=True)) == list(range(1, 12)),
    "The original 11 SocialComment rows are not present",
)

expected_contacts = {(18, 22), (22, 18), (21, 25), (25, 21)}
actual_contacts = set(ContactLink.objects.values_list("user_id", "contact_id"))
require(actual_contacts == expected_contacts, "Accepted contact links differ from the original SQL relation")

expected_message_ids = list(range(1, 21)) + list(range(26, 47))
messages = list(SocialMessage.objects.order_by("pk"))
require([message.pk for message in messages] == expected_message_ids, "The original 41 historical SocialMessage IDs are not present")
message26 = SocialMessage.objects.get(pk=26)
require(
    message26.sender_id == 18
    and message26.recipient_id == 22
    and message26.text == "Cool. If anything goes wrong, ping me immediately.",
    "Original Mikey/DeepDive message 26 differs from the SQL reference",
)

with connection.cursor() as cursor:
    cursor.execute(
        "SELECT AUTO_INCREMENT FROM information_schema.tables "
        "WHERE table_schema = DATABASE() AND table_name = 'SocialNetwork_socialuser'"
    )
    next_user_id = cursor.fetchone()[0]
require(next_user_id == 27, f"First player account should receive ID 27, got {next_user_id}")

print("PASS: 25 original users, 26 posts, 187 likes, 11 comments, 41 historical messages, original contact links and first player ID 27")
