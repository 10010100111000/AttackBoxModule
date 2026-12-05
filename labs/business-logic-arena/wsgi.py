"""Host-based dispatcher for multiple independent Web applications in one target."""
from __future__ import annotations
from apps.arena import create_app as create_arena_app
from apps.markethub.app import create_app as create_markethub_app
from apps.restaurant.app import create_app as create_restaurant_app

arena = create_arena_app()
markethub = create_markethub_app()
restaurant = create_restaurant_app()


class HostDispatcher:
    def __init__(self, applications, default):
        self.applications = {host.lower(): app for host, app in applications.items()}
        self.default = default

    def __call__(self, environ, start_response):
        host = environ.get("HTTP_HOST", "").split(":", 1)[0].lower().rstrip(".")
        application = self.applications.get(host, self.default)
        return application(environ, start_response)


application = HostDispatcher(
    {
        "arena.ttp.test": arena,
        "market.ttp.test": markethub,
        "markethub.ttp.test": markethub,
        "dine.ttp.test": restaurant,
        "kitchen.ttp.test": restaurant,
    },
    default=arena,
)
