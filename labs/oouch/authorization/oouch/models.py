from django.conf import settings
from django.db import models

class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    ssh_host = models.CharField(max_length=255, blank=True)
    ssh_username = models.CharField(max_length=80, blank=True)
    ssh_private_key = models.TextField(blank=True)

    def __str__(self):
        return self.user.username
