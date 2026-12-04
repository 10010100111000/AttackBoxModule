from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("SocialNetwork", "0002_socialuser_moderation_note"),
    ]

    operations = [
        migrations.AddField(
            model_name="socialarticle",
            name="likes_number",
            field=models.IntegerField(default=0),
        ),
        migrations.AddField(
            model_name="socialarticle",
            name="comments_number",
            field=models.IntegerField(default=0),
        ),
        migrations.AddField(
            model_name="socialarticle",
            name="is_like",
            field=models.BooleanField(default=False),
        ),
    ]
