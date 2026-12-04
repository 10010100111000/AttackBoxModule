from __future__ import annotations

import json
import subprocess
from datetime import datetime, timedelta, timezone as datetime_timezone
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from SocialNetwork.models import ContactLink, SocialArticle, SocialComment, SocialUser


SEED_FILE = Path("/root/hacknet-seed.json")
POST_10_LIKES = (2, 6, 7, 9, 12, 16, 21, 24, 25)
POST_14_LIKES = (2, 3, 13, 16, 20, 23, 24)
POST_15_LIKES = (2, 3, 4, 6, 7, 8, 9, 11, 12, 13, 14, 15, 17, 19, 21, 22, 23, 24, 25)
POST_23_LIKES = (18,)
REFERENCE_USER_IDS = {
    "hexhunter": 2,
    "rootbreaker": 3,
    "zero_day": 4,
    "cryptoraven": 5,
    "shadowcaster": 6,
    "blackhat_wolf": 7,
    "bytebandit": 8,
    "glitch": 9,
    "cyberghost": 1,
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
    "datadive": 10,
}


class Command(BaseCommand):
    help = "Seed the normal community accounts and posts for the target."

    @transaction.atomic
    def handle(self, *args, **options):
        if not SEED_FILE.is_file():
            raise RuntimeError("Root-only HackNet seed file is missing")
        seed = json.loads(SEED_FILE.read_text(encoding="utf-8"))
        if len(seed.get("post_texts", [])) != 25 or len(set(seed["post_texts"])) != 25:
            raise RuntimeError("HackNet requires 25 unique community post texts")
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
        author_ids = [user_id for user_id in seed_ids if user_id != 18]
        # The reference machine's first player-created SocialUser is ID 27.
        # Reserve and remove ID 26 so MySQL advances AUTO_INCREMENT without
        # shifting the original 25 account IDs or running DDL in atomic().
        if not SocialUser.objects.filter(pk=26).exists():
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

        for number in range(1, 26):
            if number == 10:
                author = users_by_name["glitch"]
                liked_ids = POST_10_LIKES
            elif number == 14:
                author = users_by_id[author_ids[(number * 3) % len(author_ids)]]
                liked_ids = POST_14_LIKES
            elif number == 15:
                author = users_by_id[author_ids[(number * 3) % len(author_ids)]]
                liked_ids = POST_15_LIKES
            elif number == 23:
                author = users_by_name["deepdive"]
                liked_ids = POST_23_LIKES
            else:
                author = users_by_id[author_ids[(number * 3) % len(author_ids)]]
                start = (number * 3) % len(author_ids)
                liked_ids = tuple(
                    author_ids[(start + offset * 5) % len(author_ids)]
                    for offset in range(7)
                )

            if len(set(liked_ids)) != len(liked_ids):
                raise RuntimeError(f"Post {number} has duplicate seeded likes")
            post_date = datetime(2025, 2, 10, 20, 9, tzinfo=datetime_timezone.utc) + timedelta(hours=number - 10)
            article, _ = SocialArticle.objects.update_or_create(
                pk=number,
                defaults={
                    "author": author,
                    "text": seed["post_texts"][number - 1],
                    "date": post_date,
                },
            )
            article.likes.set([users_by_id[user_id] for user_id in liked_ids])

        for first_id, second_id in ((18, 22), (21, 25)):
            ContactLink.objects.get_or_create(user=users_by_id[first_id], contact=users_by_id[second_id])
            ContactLink.objects.get_or_create(user=users_by_id[second_id], contact=users_by_id[first_id])

        comment_seeds = [
            (1, 2, 6, "The timing difference is worth keeping in the notes.", datetime(2025, 2, 10, 12, 14, tzinfo=datetime_timezone.utc)),
            (2, 4, 13, "I saw the same behavior on the staging host.", datetime(2025, 2, 10, 13, 2, tzinfo=datetime_timezone.utc)),
            (3, 5, 21, "Good catch. The default group is easy to overlook.", datetime(2025, 2, 10, 14, 25, tzinfo=datetime_timezone.utc)),
            (4, 7, 2, "Keeping the original binary saved me yesterday.", datetime(2025, 2, 10, 15, 18, tzinfo=datetime_timezone.utc)),
            (5, 9, 16, "I would check the response headers before changing the client.", datetime(2025, 2, 10, 17, 42, tzinfo=datetime_timezone.utc)),
            (6, 10, 12, "I added the capture to the shared notes.", datetime(2025, 2, 10, 20, 22, tzinfo=datetime_timezone.utc)),
            (7, 12, 3, "That parser edge case is worth a regression test.", datetime(2025, 2, 10, 21, 11, tzinfo=datetime_timezone.utc)),
            (8, 14, 20, "The working-directory change explains the difference.", datetime(2025, 2, 11, 8, 34, tzinfo=datetime_timezone.utc)),
            (9, 16, 24, "I will compare this against the previous release.", datetime(2025, 2, 11, 9, 8, tzinfo=datetime_timezone.utc)),
            (10, 18, 7, "The trace is much easier to read after filtering the probes.", datetime(2025, 2, 11, 10, 16, tzinfo=datetime_timezone.utc)),
            (11, 20, 9, "Thanks, I have added a note about the cache behavior.", datetime(2025, 2, 11, 11, 2, tzinfo=datetime_timezone.utc)),
            (12, 22, 25, "I will keep the old logs until the review is finished.", datetime(2025, 2, 11, 12, 40, tzinfo=datetime_timezone.utc)),
        ]
        for comment_id, post_id, author_id, text, date in comment_seeds:
            SocialComment.objects.update_or_create(
                pk=comment_id,
                defaults={
                    "post_id": post_id,
                    "author": users_by_id[author_id],
                    "text": text,
                    "date": date,
                },
            )

        self.stdout.write(self.style.SUCCESS(
            f"Seeded {len(users_by_id)} community accounts, 25 unique posts, "
            f"{len(comment_seeds)} comments and two accepted conversations."
        ))
