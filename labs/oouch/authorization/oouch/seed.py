import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "oouch.settings")
django.setup()

from django.contrib.auth import get_user_model
from oauth2_provider.models import Application
from oouch.models import Profile

User = get_user_model()

qtc, _ = User.objects.get_or_create(username="qtc", defaults={"email": "qtc@nonexistend.nonono"})
qtc.email = "qtc@nonexistend.nonono"
qtc.is_staff = True
qtc.is_superuser = True
qtc.set_password(os.environ["OOUCH_AUTH_ADMIN_PASSWORD"])
qtc.save()

profile, _ = Profile.objects.get_or_create(user=qtc)
profile.ssh_host = "consumer.oouch.trytopwn.test"
profile.ssh_username = "qtc"
with open(os.environ["OOUCH_QTC_SSH_PRIVATE_KEY"], "r") as key_file:
    profile.ssh_private_key = key_file.read()
profile.save()

develop, _ = User.objects.get_or_create(username="develop", defaults={"email": "develop@oouch.trytopwn.test"})
develop.set_password(os.environ["OOUCH_DEVELOPER_PASSWORD"])
develop.save()

Application.objects.get_or_create(
    client_id=os.environ["OOUCH_CONSUMER_CLIENT_ID"],
    defaults={
        "user": qtc,
        "name": "Oouch Consumer",
        "client_secret": os.environ["OOUCH_CONSUMER_CLIENT_SECRET"],
        "client_type": Application.CLIENT_CONFIDENTIAL,
        "authorization_grant_type": Application.GRANT_AUTHORIZATION_CODE,
        "redirect_uris": (
            "http://consumer.oouch.trytopwn.test:5000/oauth/connect/token\n"
            "http://consumer.oouch.trytopwn.test:5000/oauth/login/token"
        ),
    },
)

print("Authorization server database initialized")
