from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("SocialNetwork", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="socialuser",
            name="moderation_note",
            field=models.TextField(blank=True, default=""),
        ),
    ]
