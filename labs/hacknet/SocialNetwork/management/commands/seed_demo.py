from django.core.management.base import BaseCommand
from django.db import transaction
from SocialNetwork.models import SocialArticle, SocialUser


USERS = [
    ("hexhunter@ciphermail.com", "hexhunter", "H3xHunt3r!", "A seasoned reverse engineer specializing in binary exploitation."),
    ("mikey@hacknet.trytopwn.test", "backdoor_bandit", "mYd4rks1dEisH3re", "Specializes in creating and exploiting backdoors in systems."),
    ("rootbreaker@exploitmail.net", "rootbreaker", "R00tBr3@ker#", "Expert in privilege escalation and bypassing security measures."),
    ("shadowcaster@darkmail.net", "shadowcaster", "Sh@d0wC@st!", "Specializes in social engineering and OSINT."),
    ("blackhat_wolf@cypherx.com", "blackhat_wolf", "Bl@ckW0lfH@ck", "A black hat hacker with a passion for ransomware development."),
    ("glitch@cypherx.com", "glitch", "Gl1tchH@ckz", "Specializes in fault injection attacks."),
    ("codebreaker@ciphermail.com", "codebreaker", "C0d3Br3@k!", "A programmer who enjoys uncovering weak cryptographic designs."),
    ("shadowmancer@cypherx.com", "shadowmancer", "Sh@d0wM@ncer", "A master of disguise and covert operations."),
    ("whitehat@darkmail.net", "whitehat", "Wh!t3H@t2024", "An ethical hacker focused on responsible disclosure."),
    ("brute_force@ciphermail.com", "brute_force", "BrUt3F0rc3#", "Studies password security and authentication controls."),
    ("netninja@hushmail.com", "netninja", "N3tN1nj@2024", "Network security expert focused on intrusion detection."),
    ("stealth_hawk@exploitmail.net", "stealth_hawk", "St3@lthH@wk", "Focuses on stealth operations and monitoring."),
    ("virus_viper@securemail.org", "virus_viper", "V!rusV!p3r2024", "A malware researcher studying defensive techniques."),
    ("packetpirate@exploitmail.net", "packetpirate", "P@ck3tP!rat3", "A packet analyst interested in network protocols."),
    ("deepdive@hacknet.trytopwn.test", "deepdive", "D33pD!v3r", "Specializes in deep web exploration and data extraction."),
    ("bytebandit@exploitmail.net", "bytebandit", "Byt3B@nd!t123", "A skilled penetration tester and ethical hacker."),
    ("cryptoraven@securemail.org", "cryptoraven", "CrYptoR@ven42", "Cryptography enthusiast."),
    ("cyberghost@darkmail.net", "cyberghost", "Gh0stH@cker2024", "A digital nomad who studies privacy and anonymity."),
    ("darkseeker@darkmail.net", "darkseeker", "D@rkSeek3r#", "Studies anonymity and hidden services."),
    ("datadive@darkmail.net", "datadive", "D@taD1v3r", "A data miner focused on exposed records."),
    ("exploit_wizard@hushmail.com", "exploit_wizard", "Expl01tW!zard", "An expert in exploit development."),
    ("phreaker@securemail.org", "phreaker", "Phre@k3rH@ck", "Studies telecom systems and VoIP."),
    ("trojanhorse@securemail.org", "trojanhorse", "Tr0j@nH0rse!", "A malware developer focused on detection engineering."),
    ("zero_day@hushmail.com", "zero_day", "Zer0D@yH@ck", "Focused on vulnerability research."),
    ("shadowwalker@hushmail.com", "shadowwalker", "Sh@dowW@lk2024", "A digital investigator interested in incident response."),
]


class Command(BaseCommand):
    help = "Create the ordinary seeded social-network content used by the training target."

    @transaction.atomic
    def handle(self, *args, **options):
        users = []
        for email, username, password, about in USERS:
            user, _ = SocialUser.objects.update_or_create(
                email=email,
                defaults={
                    "username": username,
                    "password": password,
                    "about": about,
                    "picture": "/static/avatar.svg",
                    "is_public": True,
                    "is_hidden": False,
                },
            )
            users.append(user)

        for number in range(1, 26):
            author = users[(number * 3) % len(users)]
            article, _ = SocialArticle.objects.update_or_create(
                pk=number,
                defaults={
                    "author": author,
                    "text": [
                        "A short note on responsible disclosure and vulnerability triage.",
                        "Today I have been reviewing packet captures and service metadata.",
                        "A reminder to keep research notes reproducible and well scoped.",
                        "The best exploit is the one you can explain and then fix.",
                        "Comparing application behavior across versions can reveal subtle assumptions.",
                    ][number % 5] + f" Field note #{number}.",
                },
            )
            liked = [users[(number + offset * 4) % len(users)] for offset in range(7)]
            article.likes.set(liked)

        self.stdout.write(self.style.SUCCESS(
            f"Seeded {len(users)} social accounts and 25 posts with real like relationships."
        ))
