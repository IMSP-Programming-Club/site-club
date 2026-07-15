"""
L'application etant libre d'utilisation, ce services assure le creation
d'un compte guest pour chaque nouveau visiteur. Les id de connexion
sont liees a la session.
"""

from __future__ import annotations
from django.http import HttpRequest
from django.contrib.auth.models import User
from .services import create_guest


class GuestMiddleWare:
    """
    Factory class pour la creation des comptes
    visiteus
    """

    SESSION_KEY: str = "guest_id"

    def __init__(self, get_response) -> None:
        self.get_response = get_response

    def __call__(self, request) -> HttpRequest:
        """
        Identifie si l'utilisateur est un visiteur
        puis passe la requete au middleware suivant
        :param request: la request http

        :return : la request http
        """

        # Verifie si l'utilisateur est authentifie
        if request.user.is_authenticated:
            return self.get_response(request)

        guest_id: str = request.session.get(self.SESSION_KEY)

        # Verifier si le visiteur n'est pas deja connu
        if guest_id:
            try:
                request.user = User.objects.get(id=guest_id)

            except User.DoesNotExist:
                request.user = self.create_new_guest(request)

        else:
            request.user = self.create_new_guest(request)

        return self.get_response(request)

    def create_new_guest(self, request) -> HttpRequest:
        """
        Termine la creation du nouveau visiteur
        en stockant l'id dans le dictionnaire
        de session
        """

        user = create_guest()

        request.session[self.SESSION_KEY] = str(user.id)
        return user
