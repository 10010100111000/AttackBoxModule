from __future__ import annotations

import json
import secrets
import subprocess
from datetime import datetime, timedelta, timezone as datetime_timezone
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from SocialNetwork.models import SocialArticle, SocialUser


SEED_FILE = Path("/root/hacknet-seed.json")
POST_10_LIKES = (2, 6, 7, 9, 12, 16, 21, 24, 25)
POST_14_LIKES = (2, 3, 13, 16, 20, 23, 24)
REFERENCE_USER_IDS = {
    "hexhunter": 2,
    "rootbreaker": 3,
    "shadowcaster": 6,
    "blackhat_wolf": 7,
    "glitch": 9,
    "codebreaker": 12,
    "netninja": 13,
    "shadowmancer": 16,
    "stealth_hawk": 20,
    "whitehat": 21,
    "virus_viper": 23,
    "brute_force": 24,
    "shadowwalker": 25,
}


class Command(BaseCommand):
    help = "Seed the normal community accounts and posts for the target."

    @transaction.atomic
    def handle(self, *args, **options):
        if not SEED_FILE.is_file():
            raise RuntimeError("Root-only HackNet seed file is missing")
        seed = json.loads(SEED_FILE.read_text(encoding="utf-8"))
        users_by_id = {}
        users_by_name = {}

        for item in seed["users"]:
            generated_password = secrets.token_urlsafe(18)
            user, _ = SocialUser.objects.get_or_create(
                email=item["email"],
                defaults={
                    "id": item["id"],
                    "username": item["username"],
                    "password": generated_password,
                    "about": item["about"],
                    "picture": "avatar.svg",
                    "is_public": item.get("is_public", True),
                    "is_hidden": item.get("is_hidden", False),
                },
            )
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
        if len(seed_ids) != 25 or seed_ids != list(range(2, 27)):
            raise RuntimeError("HackNet seed accounts must occupy IDs 2 through 26")
        for username, expected_id in REFERENCE_USER_IDS.items():
            if users_by_name[username].pk != expected_id:
                raise RuntimeError(
                    f"Reference account ID mismatch for {username}: expected {expected_id}, got {users_by_name[username].pk}"
                )
        if users_by_name["backdoor_bandit"].pk != 4:
            raise RuntimeError("The Mikey application account must retain the expected ID 4")

        for number in range(1, 26):
            if number == 10:
                author = users_by_name["glitch"]
                liked_ids = POST_10_LIKES
            elif number == 14:
                author = users_by_id[seed_ids[(number * 3) % len(seed_ids)]]
                liked_ids = POST_14_LIKES
            else:
                author = users_by_id[seed_ids[(number * 3) % len(seed_ids)]]
                start = (number * 3) % len(seed_ids)
                liked_ids = tuple(
                    seed_ids[(start + offset * 4) % len(seed_ids)]
                    for offset in range(7)
                )

            post_date = datetime(2025, 2, 10, 20, 9, tzinfo=datetime_timezone.utc) + timedelta(hours=number - 10)
            article, _ = SocialArticle.objects.update_or_create(
                pk=number,
                defaults={
                    "author": author,
                    "text": seed["post_templates"][number % len(seed["post_templates"])] + f" Field note #{number}.",
                    "date": post_date,
                },
            )
            article.likes.set([users_by_id[user_id] for user_id in liked_ids])

        self.stdout.write(self.style.SUCCESS(
            f"Seeded {len(users_by_id)} community accounts and 25 posts."
        ))
