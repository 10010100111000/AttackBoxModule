import os
from django.apps import AppConfig


class OouchConfig(AppConfig):
    name = "oouch"
    verbose_name = "Oouch Authorization"
    path = os.path.dirname(os.path.abspath(__file__))
