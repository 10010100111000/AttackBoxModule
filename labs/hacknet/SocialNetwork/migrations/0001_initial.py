from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="SocialUser",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("email", models.EmailField(max_length=254, unique=True)),
                ("username", models.CharField(max_length=150, unique=True)),
                ("password", models.CharField(max_length=255)),
                ("picture", models.CharField(default="/static/avatar.svg", max_length=255)),
                ("about", models.TextField(blank=True)),
                ("contact_requests", models.PositiveIntegerField(default=0)),
                ("unread_messages", models.PositiveIntegerField(default=0)),
                ("is_public", models.BooleanField(default=True)),
                ("is_hidden", models.BooleanField(default=False)),
                ("two_fa", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(default=django.utils.timezone.now)),
            ],
        ),
        migrations.CreateModel(
            name="SocialArticle",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("text", models.TextField()),
                ("date", models.DateTimeField(default=django.utils.timezone.now)),
                ("author", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="articles", to="SocialNetwork.socialuser")),
            ],
        ),
        migrations.CreateModel(
            name="SocialComment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("text", models.TextField(max_length=2000)),
                ("date", models.DateTimeField(default=django.utils.timezone.now)),
                ("author", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="SocialNetwork.socialuser")),
                ("post", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="comments", to="SocialNetwork.socialarticle")),
            ],
        ),
        migrations.CreateModel(
            name="ContactRequest",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("status", models.CharField(choices=[("pending", "Pending"), ("accepted", "Accepted")], default="pending", max_length=12)),
                ("created_at", models.DateTimeField(default=django.utils.timezone.now)),
                ("recipient", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="received_contact_requests", to="SocialNetwork.socialuser")),
                ("sender", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="sent_contact_requests", to="SocialNetwork.socialuser")),
            ],
        ),
        migrations.CreateModel(
            name="ContactLink",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(default=django.utils.timezone.now)),
                ("contact", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="linked_by", to="SocialNetwork.socialuser")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="contact_links", to="SocialNetwork.socialuser")),
            ],
        ),
        migrations.CreateModel(
            name="SocialMessage",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("text", models.TextField(max_length=4000)),
                ("date", models.DateTimeField(default=django.utils.timezone.now)),
                ("is_read", models.BooleanField(default=False)),
                ("recipient", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="received_messages", to="SocialNetwork.socialuser")),
                ("sender", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="sent_messages", to="SocialNetwork.socialuser")),
            ],
            options={"ordering": ["date", "pk"]},
        ),
        migrations.AddField(
            model_name="socialarticle",
            name="likes",
            field=models.ManyToManyField(blank=True, related_name="liked_posts", to="SocialNetwork.socialuser"),
        ),
        migrations.AddConstraint(
            model_name="contactrequest",
            constraint=models.UniqueConstraint(fields=("sender", "recipient"), name="unique_contact_request"),
        ),
        migrations.AddConstraint(
            model_name="contactlink",
            constraint=models.UniqueConstraint(fields=("user", "contact"), name="unique_contact_link"),
        ),
    ]
