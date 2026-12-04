from __future__ import annotations

import json
import subprocess
from datetime import datetime, timezone as datetime_timezone
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from SocialNetwork.models import ContactLink, SocialArticle, SocialComment, SocialUser


SEED_FILE = Path("/root/hacknet-seed.json")
REFERENCE_USER_IDS = {
    "cyberghost": 1,
    "hexhunter": 2,
    "rootbreaker": 3,
    "zero_day": 4,
    "cryptoraven": 5,
    "shadowcaster": 6,
    "blackhat_wolf": 7,
    "bytebandit": 8,
    "glitch": 9,
    "datadive": 10,
    "phreaker": 11,
    "codebreaker": 12,
    "netninja": 13,
    "packetpirate": 14,
    "darkseeker": 15,
    "shadowmancer": 16,
    "trojanhorse": 17,
    "backdoor_bandit": 18,
    "exploit_wizard": 19,
    "stealth_hawk": 20,
    "whitehat": 21,
    "deepdive": 22,
    "virus_viper": 23,
    "brute_force": 24,
    "shadowwalker": 25,
}


def parse_datetime(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=datetime_timezone.utc)
    return parsed


class Command(BaseCommand):
    help = "Seed the original HackNet community records and the TryToPwn checkpoint marker."

    @transaction.atomic
    def handle(self, *args, **options):
        if not SEED_FILE.is_file():
            raise RuntimeError("Root-only HackNet seed file is missing")
        seed = json.loads(SEED_FILE.read_text(encoding="utf-8"))
        posts = seed.get("posts", [])
        comments = seed.get("comments", [])
        if len(posts) != 26 or [item["id"] for item in posts] != list(range(1, 27)):
            raise RuntimeError("HackNet must preserve the 26 original SocialArticle records")
        if len({item["text"] for item in posts}) != 26:
            raise RuntimeError("Original HackNet post text must remain unique")
        if len(comments) != 11 or [item["id"] for item in comments] != list(range(1, 12)):
            raise RuntimeError("HackNet must preserve the 11 original SocialComment records")
        for item in posts:
            if len(item["liked_by"]) != item["likes_number"]:
                raise RuntimeError(f"Post {item['id']} like counter differs from the original relation set")
        comment_counts = {}
        for item in comments:
            comment_counts[item["post_id"]] = comment_counts.get(item["post_id"], 0) + 1
        for item in posts:
            if comment_counts.get(item["id"], 0) != item["comments_number"]:
                raise RuntimeError(f"Post {item['id']} comment counter differs from the original comment set")

        users_by_id = {}
        users_by_name = {}
        for item in seed["users"]:
            user, _ = SocialUser.objects.get_or_create(
                email=item["email"],
                defaults={
                    "id": item["id"],
                    "username": item["username"],
                    "password": item["password"],
                    "about": item["about"],
                    "moderation_note": item.get("moderation_note", ""),
                    "picture": "avatar.svg",
                    "is_public": item.get("is_public", True),
                    "is_hidden": item.get("is_hidden", False),
                    "two_fa": item.get("two_fa", False),
                },
            )
            expected_note = item.get("moderation_note", "")
            if user.moderation_note != expected_note:
                user.moderation_note = expected_note
                user.save(update_fields=["moderation_note"])
            if user.pk != item["id"]:
                raise RuntimeError(
                    f"Seed ID mismatch for {item['username']}: expected {item['id']}, got {user.pk}"
                )
            if item.get("linux_user"):
                subprocess.run(
                    ["chpasswd"],
                    input=f"{item['linux_user']}:{user.password}\n",
                    text=True,
                    check=True,
                )
            users_by_id[user.pk] = user
            users_by_name[user.username] = user

        seed_ids = sorted(users_by_id)
        if len(seed_ids) != 25 or seed_ids != list(range(1, 26)):
            raise RuntimeError("HackNet seed accounts must preserve original IDs 1 through 25")
        if not SocialUser.objects.filter(pk=26).exists():
            # The reference machine's first player-created account is ID 27.
            # Reserve and remove ID 26 without shifting the original accounts.
            reserved = SocialUser.objects.create(
                pk=26,
                email="reserved-id-26@hacknet.trytopwn.test",
                username="reserved-id-26",
                password="reserved",
                picture="avatar.svg",
                about="",
                is_public=False,
                is_hidden=True,
            )
            reserved.delete()

        for username, expected_id in REFERENCE_USER_IDS.items():
            if users_by_name[username].pk != expected_id:
                raise RuntimeError(
                    f"Reference account ID mismatch for {username}: expected {expected_id}, got {users_by_name[username].pk}"
                )
        if not users_by_name["backdoor_bandit"].moderation_note.startswith("TTP{"):
            raise RuntimeError("The Mikey internal note is missing its seeded assessment marker")

        for item in posts:
            article, _ = SocialArticle.objects.update_or_create(
                pk=item["id"],
                defaults={
                    "author": users_by_id[item["author_id"]],
                    "text": item["text"],
                    "date": parse_datetime(item["date"]),
                    "likes_number": item["likes_number"],
                    "comments_number": item["comments_number"],
                    "is_like": item["is_like"],
                },
            )
            article.likes.set([users_by_id[user_id] for user_id in item["liked_by"]])
            if article.likes.count() != article.likes_number:
                raise RuntimeError(f"Post {article.pk} like relation count changed during seeding")

        for first_id, second_id in ((18, 22), (21, 25)):
            ContactLink.objects.get_or_create(user=users_by_id[first_id], contact=users_by_id[second_id])
            ContactLink.objects.get_or_create(user=users_by_id[second_id], contact=users_by_id[first_id])

        for item in comments:
            SocialComment.objects.update_or_create(
                pk=item["id"],
                defaults={
                    "post_id": item["post_id"],
                    "author": users_by_id[item["author_id"]],
                    "text": item["text"],
                    "date": parse_datetime(item["date"]),
                },
            )

        self.stdout.write(self.style.SUCCESS(
            f"Seeded {len(users_by_id)} original accounts, {len(posts)} original posts, "
            f"{len(comments)} original comments and two accepted contact pairs."
        ))
