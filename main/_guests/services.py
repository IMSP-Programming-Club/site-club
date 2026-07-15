"""Module gerant la creation des comptes utilisateus"""

from .utils import generate_username
from django.contrib.auth.models import User
from .models import GuestProfile
from random import choice


DICEBEAR_STYLES: list[str] = [
    "adventurer-neutral",
    "adventurer",
    "avataaars-neutral",
    "avataaars",
    "big-ears-neutral",
    "big-ears",
    "big-smile",
    "bottts-neutral",
    "bottts",
    "croodles-neutral",
    "croodles",
    "disco",
    "dylan",
    "fun-emoji",
    "glass",
    "glyphs",
    "icons",
    "identicon",
    "initial-face",
    "initials",
    "lorelei-neutral",
    "lorelei",
    "micah",
    "miniavs",
    "notionists-neutral",
    "notionists",
    "open-peeps",
    "personas",
    "pixel-art-neutral",
    "pixel-art",
    "rings",
    "shape-grid",
    "shapes",
    "stripes",
    "thumbs",
    "toon-head",
    "triangles",
]


def create_guest() -> User:
    """
    Creer l'utilisateur avec un nom d'utilisateur
    aleatoire

    :return guest_user: le modele User correspondant au compte
    de l'utilisateur
    """
    username = generate_username()
    user = User.objects.create_user(username=username, password=None)
    user.set_unusable_password()
    user.save()
    GuestProfile.objects.create(
        user=user,
        avatar_style=choice(DICEBEAR_STYLES),
    )
    return user
