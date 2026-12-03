from __future__ import annotations

import json
import secrets
import subprocess
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from SocialNetwork.models import SocialArticle, SocialUser


SEED_FILE = Path("/root/hacknet-seed.json")


class Command(BaseCommand):
    help = "Seed the normal community accounts and posts for the target."

    @transaction.atomic
    def handle(self, *args, **options):
        if not SEED_FILE.is_file():
            raise RuntimeError("Root-only HackNet seed file is missing")
        seed = json.loads(SEED_FILE.read_text(encoding="utf-8"))
        users = []
        for index, item in enumerate(seed["users"], start=2):
            generated_password = secrets.token_urlsafe(18)
            user, _ = SocialUser.objects.get_or_create(
                email=item["email"],
                defaults={
                    "id": index,
                    "username": item["username"],
                    "password": generated_password,
                    "about": item["about"],
                    "picture": "avatar.svg",
                    "is_public": item.get("is_public", True),
                    "is_hidden": item.get("is_hidden", False),
                },
            )
            if item.get("linux_user"):
                subprocess.run(
                    ["chpasswd"],
                    input=f"{item['linux_user']}:{user.password}\n",
                    text=True,
                    check=True,
                )
            users.append(user)

        for number in range(1, 26):
            author = users[(number * 3) % len(users)]
            article, _ = SocialArticle.objects.update_or_create(
                pk=number,
                defaults={
                    "author": author,
                    "text": seed["post_templates"][number % len(seed["post_templates"])] + f" Field note #{number}.",
                },
            )
            liked = [users[(number + offset * 4) % len(users)] for offset in range(7)]
            article.likes.set(liked)

        if users[5].username != "glitch" or users[1].username != "backdoor_bandit":
            raise RuntimeError("HackNet seed order no longer matches the original post-10 attack path")

        self.stdout.write(self.style.SUCCESS(
            f"Seeded {len(users)} community accounts and 25 posts."
        ))
