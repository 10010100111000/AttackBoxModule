import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECRET_KEY = os.environ.get("OOUCH_AUTH_SECRET", "oouch-authorization-session-secret")
DEBUG = False
ALLOWED_HOSTS = ["*", "authorization.oouch.trytopwn.test"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "oauth2_provider",
    "oouch.apps.OouchConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
]

ROOT_URLCONF = "oouch.urls"
WSGI_APPLICATION = "oouch.wsgi.application"
LOGIN_URL = "/login/"
LOGIN_REDIRECT_URL = "/profile/"
LOGOUT_REDIRECT_URL = "/"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [os.path.join(BASE_DIR, "templates")],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": os.environ.get("OOUCH_AUTH_DB", "Authorization"),
        "USER": os.environ.get("OOUCH_AUTH_DB_USER", "authorization"),
        "PASSWORD": os.environ["OOUCH_AUTH_DB_PASSWORD"],
        "HOST": os.environ.get("OOUCH_DB_HOST", "127.0.0.1"),
        "PORT": os.environ.get("OOUCH_DB_PORT", "3306"),
        "OPTIONS": {"charset": "utf8mb4"},
    }
}

AUTH_PASSWORD_VALIDATORS = []
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_L10N = True
USE_TZ = True
STATIC_URL = "/static/"
STATIC_ROOT = os.path.join(BASE_DIR, "static-root")
STATICFILES_DIRS = [os.path.join(BASE_DIR, "static")]
MIGRATION_MODULES = {"oouch": None}

OAUTH2_PROVIDER = {
    "SCOPES": {
        "read": "Read access to account profile and SSH connection information",
        "write": "Write access",
    },
    "ACCESS_TOKEN_EXPIRE_SECONDS": 3600,
    "AUTHORIZATION_CODE_EXPIRE_SECONDS": 300,
    "PKCE_REQUIRED": False,
}
