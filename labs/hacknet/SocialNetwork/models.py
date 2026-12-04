from django.db import models
from django.utils import timezone


class SocialUser(models.Model):
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=150, unique=True)
    # The historical application stores these values as recoverable text.
    password = models.CharField(max_length=255)
    picture = models.ImageField(upload_to="avatars/", default="avatar.svg")
    about = models.TextField(blank=True)
    moderation_note = models.TextField(blank=True, default="")
    contact_requests = models.PositiveIntegerField(default=0)
    unread_messages = models.PositiveIntegerField(default=0)
    is_public = models.BooleanField(default=True)
    is_hidden = models.BooleanField(default=False)
    two_fa = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.username


class SocialArticle(models.Model):
    author = models.ForeignKey(SocialUser, on_delete=models.CASCADE, related_name="articles")
    text = models.TextField()
    date = models.DateTimeField(default=timezone.now)
    likes = models.ManyToManyField(SocialUser, related_name="liked_posts", blank=True)
    likes_number = models.IntegerField(default=0)
    comments_number = models.IntegerField(default=0)
    is_like = models.BooleanField(default=False)

    def __str__(self):
        return f"Post {self.pk} by {self.author.username}"


class SocialComment(models.Model):
    post = models.ForeignKey(SocialArticle, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(SocialUser, on_delete=models.CASCADE)
    text = models.TextField(max_length=2000)
    date = models.DateTimeField(default=timezone.now)


class ContactRequest(models.Model):
    PENDING = "pending"
    ACCEPTED = "accepted"
    STATUS_CHOICES = [(PENDING, "Pending"), (ACCEPTED, "Accepted")]
    sender = models.ForeignKey(SocialUser, on_delete=models.CASCADE, related_name="sent_contact_requests")
    recipient = models.ForeignKey(SocialUser, on_delete=models.CASCADE, related_name="received_contact_requests")
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default=PENDING)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["sender", "recipient"], name="unique_contact_request")
        ]


class ContactLink(models.Model):
    user = models.ForeignKey(SocialUser, on_delete=models.CASCADE, related_name="contact_links")
    contact = models.ForeignKey(SocialUser, on_delete=models.CASCADE, related_name="linked_by")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "contact"], name="unique_contact_link")
        ]


class SocialMessage(models.Model):
    sender = models.ForeignKey(SocialUser, on_delete=models.CASCADE, related_name="sent_messages")
    recipient = models.ForeignKey(SocialUser, on_delete=models.CASCADE, related_name="received_messages")
    text = models.TextField(max_length=4000)
    date = models.DateTimeField(default=timezone.now)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["date", "pk"]
