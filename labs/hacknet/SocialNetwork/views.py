import os
import uuid
from functools import wraps

from django.contrib import messages
from django.core.cache import cache
from django.db.models import Q
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template import engines
from django.utils import timezone
from PIL import Image, UnidentifiedImageError
from urllib.error import URLError
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET
from django.views.decorators.cache import cache_page
from django.views.decorators.vary import vary_on_cookie
from django.views.decorators.http import require_http_methods, require_POST

from .models import (
    ContactLink,
    ContactRequest,
    SocialArticle,
    SocialComment,
    SocialMessage,
    SocialUser,
)


def current_user(request):
    email = request.session.get("email")
    if not email:
        return None
    try:
        return SocialUser.objects.get(email=email)
    except SocialUser.DoesNotExist:
        request.session.flush()
        return None


def login_required(view):
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if current_user(request) is None:
            return redirect("index")
        return view(request, *args, **kwargs)
    return wrapped


def are_contacts(first, second):
    return ContactLink.objects.filter(user=first, contact=second).exists()


NEWS_FEED_URL = "https://feeds.feedburner.com/TheHackersNews"


def get_news():
    cached = cache.get("hacknet:news-feed")
    if cached is not None:
        return cached

    news = []
    request = Request(
        NEWS_FEED_URL,
        headers={"User-Agent": "HackNetSocial/1.0 (+https://trytopwn.com)"},
    )
    try:
        with urlopen(request, timeout=3) as response:
            document = ET.fromstring(response.read(1024 * 1024))
        for item in document.findall("./channel/item")[:5]:
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            if title and link.startswith(("https://", "http://")):
                news.append({"title": title, "link": link})
    except (OSError, URLError, ET.ParseError, TimeoutError):
        news = []

    cache.set("hacknet:news-feed", news, timeout=300)
    return news


def index(request):
    if current_user(request):
        return redirect("explore")
    return render(request, "SocialNetwork/index.html")


def register(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip().lower()
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        if not email or not username or not password:
            messages.error(request, "Complete every field before creating an account.")
        elif SocialUser.objects.filter(Q(email=email) | Q(username=username)).exists():
            messages.error(request, "User exists. Choose a different email and username.")
        else:
            SocialUser.objects.create(
                email=email,
                username=username,
                password=password,
                picture="avatar.svg",
                about="",
                is_hidden=True,
            )
            messages.success(request, "User created. You can now sign in.")
    return render(request, "SocialNetwork/register.html")


def login_view(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")
        user = SocialUser.objects.filter(email=email, password=password).first()
        if user:
            request.session.cycle_key()
            request.session["email"] = user.email
            return redirect("profile")
        messages.error(request, "The email or password was not accepted.")
    return render(request, "SocialNetwork/login.html")


@require_http_methods(["GET", "POST"])
def logout_view(request):
    request.session.flush()
    return redirect("index")


@login_required
def profile(request):
    user = current_user(request)
    return redirect("profile_view", pk=user.pk)


@login_required
def profile_view(request, pk):
    viewer = current_user(request)
    profile_user = get_object_or_404(SocialUser, pk=pk)
    if profile_user.is_hidden and profile_user.pk != viewer.pk:
        raise Http404
    articles = profile_user.articles.select_related("author").prefetch_related("likes", "comments__author").order_by("-date")
    outgoing = ContactRequest.objects.filter(sender=viewer, recipient=profile_user, status=ContactRequest.PENDING).exists()
    incoming = ContactRequest.objects.filter(sender=profile_user, recipient=viewer, status=ContactRequest.PENDING).exists()
    return render(request, "SocialNetwork/profile.html", {
        "profile_user": profile_user,
        "viewer": viewer,
        "articles": articles,
        "is_owner": viewer.pk == profile_user.pk,
        "is_contact": are_contacts(viewer, profile_user),
        "outgoing_request": outgoing,
        "incoming_request": incoming,
    })


@login_required
def profile_edit(request):
    user = current_user(request)
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip().lower()
        about = request.POST.get("about", "").strip()
        if not username:
            messages.error(request, "Username cannot be empty.")
        elif SocialUser.objects.exclude(pk=user.pk).filter(username=username).exists():
            messages.error(request, "That username is already in use.")
        elif email and SocialUser.objects.exclude(pk=user.pk).filter(email=email).exists():
            messages.error(request, "That email address is already in use.")
        else:
            user.username = username
            if email:
                user.email = email
                request.session["email"] = email
            user.about = about
            user.is_public = request.POST.get("is_public") == "on"
            if "is_hidden" in request.POST:
                user.is_hidden = request.POST.get("is_hidden") == "on"
            picture = request.FILES.get("picture")
            if picture and picture.name and picture.size > 0:
                suffix = os.path.splitext(picture.name)[1].lower()
                if suffix not in {".png", ".jpg", ".jpeg", ".webp"}:
                    messages.error(request, "Choose a PNG, JPG or WebP image.")
                    return render(request, "SocialNetwork/profile_edit.html", {"user": user})
                try:
                    image = Image.open(picture)
                    image.verify()
                    if image.format not in {"PNG", "JPEG", "WEBP"}:
                        raise ValueError("Unsupported image format")
                    picture.seek(0)
                except (UnidentifiedImageError, OSError, ValueError):
                    messages.error(request, "The uploaded file is not a valid PNG, JPG or WebP image.")
                    return render(request, "SocialNetwork/profile_edit.html", {"user": user})
                picture.name = f"{uuid.uuid4().hex}{suffix}"
                user.picture = picture
            user.save()
            # The container keeps a restrictive umask for private cache files.
            # Public avatar files and their directory must remain readable by
            # Nginx's separate www-data worker.
            if picture and user.picture.name.startswith("avatars/"):
                avatar_directory = os.path.dirname(user.picture.path)
                os.chmod(avatar_directory, 0o755)
                os.chmod(user.picture.path, 0o644)
            messages.success(request, "Profile updated.")
            return redirect("profile_view", pk=user.pk)
    return render(request, "SocialNetwork/profile_edit.html", {"user": user})


@login_required
def post_create(request):
    user = current_user(request)
    if request.method == "POST":
        text = request.POST.get("text", "").strip()
        if not text:
            messages.error(request, "A post cannot be empty.")
        elif len(text) > 5000:
            messages.error(request, "Keep posts under 5,000 characters.")
        else:
            article = SocialArticle.objects.create(author=user, text=text)
            messages.success(request, "Your post is now visible in Explore.")
            return redirect("profile_view", pk=user.pk)
    return render(request, "SocialNetwork/post_create.html")


@login_required
@cache_page(60)
@vary_on_cookie
def explore(request):
    user = current_user(request)
    keyword = request.GET.get("keyword", "").strip()
    posts = SocialArticle.objects.select_related("author").prefetch_related("likes", "comments__author").order_by("-date")
    if keyword:
        posts = posts.filter(text__icontains=keyword)
    all_posts = list(posts)
    visible = []
    for post in all_posts:
        if not post.author.is_hidden or post.author_id == user.pk:
            post.is_like = post.likes.filter(pk=user.pk).exists()
            for liker in post.likes.all():
                if liker.is_hidden and liker.pk != user.pk:
                    post.likes_number = max(0, post.likes_number - 1)
            visible.append(post)
    try:
        page = int(request.GET.get("page", "1") or "1")
    except (TypeError, ValueError):
        page = 1
    page = max(1, page)
    start = (page - 1) * 10
    page_posts = visible[start:start + 10]
    request.session["requests"] = user.received_contact_requests.filter(status=ContactRequest.PENDING).count()
    request.session["messages"] = user.received_messages.filter(is_read=False).count()
    return render(request, "SocialNetwork/explore.html", {
        "posts": page_posts,
        "keyword": keyword,
        "page": page,
        "has_next": len(visible) > start + 10,
        "news": get_news(),
    })


@login_required
def search(request):
    query = request.GET.get("q", "").strip()
    users = SocialUser.objects.none()
    posts = SocialArticle.objects.none()
    if query:
        users = SocialUser.objects.filter(
            Q(username__icontains=query) | Q(email__icontains=query) | Q(about__icontains=query),
            is_public=True,
            is_hidden=False,
        ).order_by("username")[:30]
        posts = SocialArticle.objects.filter(text__icontains=query, author__is_hidden=False).select_related("author").order_by("-date")[:20]
    return render(request, "SocialNetwork/search.html", {"query": query, "users": users, "posts": posts})


@login_required
@require_POST
def like(request, pk):
    user = current_user(request)
    article = get_object_or_404(SocialArticle, pk=pk)
    if article.likes.filter(pk=user.pk).exists():
        article.likes.remove(user)
        article.likes_number = max(0, article.likes_number - 1)
        liked = False
    else:
        article.likes.add(user)
        article.likes_number += 1
        liked = True
    article.save(update_fields=["likes_number"])
    return JsonResponse({"liked": liked, "count": article.likes_number})


@login_required
def likes(request, pk):
    session_user = current_user(request)
    post = get_object_or_404(SocialArticle, pk=pk)
    users = post.likes.all()

    # Deliberately faithful to the public HackNet source excerpt: user-controlled
    # usernames are concatenated into Django template source and compiled.
    engine = engines["django"]
    template_string = ""
    context = {"users": users}

    for user in users:
        if not user.is_hidden or user == session_user:
            template_string += (
                '<div class="likes-review-item"><a href="/profile/' + str(user.pk) +
                '"><img src="' + user.picture.url + '" title="' + user.username + '"></a></div>'
            )

    try:
        template = engine.from_string(template_string)
    except Exception:
        template = engine.from_string(
            '<div class="likes-review-item"><a>Something went wrong...</a></div>'
        )
    return HttpResponse(template.render(context, request))


@login_required
@require_POST
def comment(request, pk):
    user = current_user(request)
    article = get_object_or_404(SocialArticle, pk=pk)
    text = request.POST.get("text", "").strip()
    if not are_contacts(user, article.author) and user.pk != article.author_id:
        messages.error(request, "Add the author to your contacts before commenting.")
    elif text and len(text) <= 2000:
        SocialComment.objects.create(post=article, author=user, text=text)
        article.comments_number += 1
        article.save(update_fields=["comments_number"])
        messages.success(request, "Comment added.")
    else:
        messages.error(request, "Enter a comment under 2,000 characters.")
    return redirect("explore")


@login_required
def contacts(request):
    user = current_user(request)
    incoming = ContactRequest.objects.filter(recipient=user, status=ContactRequest.PENDING).select_related("sender")
    outgoing = ContactRequest.objects.filter(sender=user, status=ContactRequest.PENDING).select_related("recipient")
    links = ContactLink.objects.filter(user=user).select_related("contact")
    return render(request, "SocialNetwork/contacts.html", {
        "incoming": incoming,
        "outgoing": outgoing,
        "contacts": [link.contact for link in links],
    })


@login_required
@require_POST
def request_contact(request, pk):
    user = current_user(request)
    target = get_object_or_404(SocialUser, pk=pk)
    if target.pk == user.pk:
        messages.error(request, "You cannot add yourself as a contact.")
    elif are_contacts(user, target):
        messages.info(request, "You are already contacts.")
    else:
        ContactRequest.objects.get_or_create(sender=user, recipient=target)
        target.contact_requests = target.received_contact_requests.filter(status=ContactRequest.PENDING).count()
        target.save(update_fields=["contact_requests"])
        messages.success(request, "Contact request sent.")
    return redirect("profile_view", pk=target.pk)


@login_required
@require_POST
def accept_contact(request, pk):
    user = current_user(request)
    contact_request = get_object_or_404(ContactRequest, pk=pk, recipient=user, status=ContactRequest.PENDING)
    contact_request.status = ContactRequest.ACCEPTED
    contact_request.save(update_fields=["status"])
    ContactLink.objects.get_or_create(user=user, contact=contact_request.sender)
    ContactLink.objects.get_or_create(user=contact_request.sender, contact=user)
    user.contact_requests = user.received_contact_requests.filter(status=ContactRequest.PENDING).count()
    user.save(update_fields=["contact_requests"])
    messages.success(request, f"You and {contact_request.sender.username} are now contacts.")
    return redirect("contacts")


@login_required
def messages_home(request):
    user = current_user(request)
    conversations = []
    links = ContactLink.objects.filter(user=user).select_related("contact")
    for link in links:
        contact = link.contact
        thread = SocialMessage.objects.filter(
            Q(sender=user, recipient=contact) | Q(sender=contact, recipient=user)
        ).order_by("-date", "-pk")
        conversations.append({
            "contact": contact,
            "last_message": thread.first(),
            "unread_count": thread.filter(sender=contact, recipient=user, is_read=False).count(),
        })
    conversations.sort(
        key=lambda item: item["last_message"].date if item["last_message"] else item["contact"].created_at,
        reverse=True,
    )
    return render(request, "SocialNetwork/messages.html", {"conversations": conversations})


@login_required
def conversation(request, pk):
    user = current_user(request)
    contact = get_object_or_404(SocialUser, pk=pk)
    if not are_contacts(user, contact):
        messages.error(request, "Messages are available to contacts only.")
        return redirect("contacts")
    if request.method == "POST":
        text = request.POST.get("text", "").strip()
        if text and len(text) <= 4000:
            SocialMessage.objects.create(sender=user, recipient=contact, text=text)
            return redirect("conversation", pk=contact.pk)
        messages.error(request, "Enter a message under 4,000 characters.")
    conversation_messages = SocialMessage.objects.filter(
        Q(sender=user, recipient=contact) | Q(sender=contact, recipient=user)
    ).select_related("sender", "recipient")
    SocialMessage.objects.filter(sender=contact, recipient=user, is_read=False).update(is_read=True)
    user.unread_messages = user.received_messages.filter(is_read=False).count()
    user.save(update_fields=["unread_messages"])
    return render(request, "SocialNetwork/conversation.html", {
        "contact": contact,
        "conversation_messages": conversation_messages,
    })
