import base64
import binascii

from django.contrib.auth import authenticate, get_user_model, login
from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods
from oauth2_provider.decorators import protected_resource
from oauth2_provider.exceptions import OAuthToolkitError
from oauth2_provider.models import get_application_model
from oauth2_provider.views.application import ApplicationList, ApplicationRegistration
from oauth2_provider.views.base import AuthorizationView

from .models import Profile


def basic_user(request):
    header = request.META.get("HTTP_AUTHORIZATION", "")
    if not header.startswith("Basic "):
        return None
    try:
        raw = base64.b64decode(header.split(None, 1)[1]).decode("utf-8")
        username, password = raw.split(":", 1)
    except (ValueError, UnicodeDecodeError, binascii.Error):
        return None
    return authenticate(username=username, password=password)


def basic_required_response(realm):
    response = HttpResponse("Authentication required", status=401)
    response["WWW-Authenticate"] = 'Basic realm="' + realm + '"'
    return response


class DeveloperApplicationRegistration(ApplicationRegistration):
    def dispatch(self, request, *args, **kwargs):
        user = basic_user(request)
        if user is None or user.username != "develop":
            return basic_required_response("Oouch Developer Access")
        if not request.user.is_authenticated() or request.user.pk != user.pk:
            login(request, user)
        return super().dispatch(request, *args, **kwargs)


class AdministratorApplicationList(ApplicationList):
    def dispatch(self, request, *args, **kwargs):
        user = basic_user(request)
        if user is None or user.username != "qtc":
            return basic_required_response("Oouch Admin Only")
        if not request.user.is_authenticated() or request.user.pk != user.pk:
            login(request, user)
        return super().dispatch(request, *args, **kwargs)


class OouchAuthorizationView(AuthorizationView):
    def get(self, request, *args, **kwargs):
        # The original endpoint accepts the final allow=Authorize request over
        # GET and does not validate a CSRF token on this state-changing action.
        if request.GET.get("allow", "").lower() in ("authorize", "true", "1"):
            try:
                scopes, credentials = self.validate_authorization_request(request)
            except OAuthToolkitError as error:
                return self.error_response(error, application=None)
            application = get_application_model().objects.get(client_id=credentials["client_id"])
            uri, headers, body, status = self.create_authorization_response(
                request=request,
                scopes=" ".join(scopes),
                credentials=credentials,
                allow=True,
            )
            return self.redirect(uri, application)
        return super().get(request, *args, **kwargs)


@require_http_methods(["GET", "POST"])
def register(request):
    User = get_user_model()
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        email = request.POST.get("email", "").strip()
        ssh_host = request.POST.get("ssh_host", "").strip()
        ssh_username = request.POST.get("ssh_username", "").strip()
        if not username or not password:
            return render(request, "registration/register.html", {"error": "Username and password are required."})
        if User.objects.filter(username=username).exists():
            return render(request, "registration/register.html", {"error": "That username is already registered."})
        user = User.objects.create_user(username=username, password=password, email=email)
        Profile.objects.create(user=user, ssh_host=ssh_host, ssh_username=ssh_username)
        login(request, user)
        return redirect("profile")
    return render(request, "registration/register.html")


@require_http_methods(["GET", "POST"])
def profile(request):
    if not request.user.is_authenticated():
        return redirect("login")
    profile_record, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        request.user.first_name = request.POST.get("first_name", "")[:150]
        request.user.last_name = request.POST.get("last_name", "")[:150]
        request.user.email = request.POST.get("email", "")[:254]
        profile_record.ssh_host = request.POST.get("ssh_host", "")[:255]
        profile_record.ssh_username = request.POST.get("ssh_username", "")[:80]
        request.user.save()
        profile_record.save()
    return render(request, "registration/profile.html", {"profile_user": request.user, "profile_record": profile_record})


def home(request):
    return render(request, "home.html")


@protected_resource(scopes=["read"])
def get_user(request):
    user = request.resource_owner
    return JsonResponse({
        "id": user.id,
        "username": user.username,
        "firstname": user.first_name,
        "lastname": user.last_name,
        "email": user.email,
    })


@protected_resource(scopes=["read"])
def get_ssh(request):
    user = request.resource_owner
    profile_record, _ = Profile.objects.get_or_create(user=user)
    return JsonResponse({
        "ssh_server": profile_record.ssh_host,
        "ssh_user": profile_record.ssh_username,
        "ssh_key": profile_record.ssh_private_key,
    })
