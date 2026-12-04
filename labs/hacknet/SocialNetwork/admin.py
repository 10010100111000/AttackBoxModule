from django.contrib import admin
from .models import ContactLink, ContactRequest, SocialArticle, SocialComment, SocialMessage, SocialUser

admin.site.register(SocialUser)
admin.site.register(SocialArticle)
admin.site.register(SocialComment)
admin.site.register(ContactRequest)
admin.site.register(ContactLink)
admin.site.register(SocialMessage)
