from django.http import HttpResponse
from django.contrib.auth.models import User
from .utils import generate_avatar


def avatar(request, user_id: int) -> HttpResponse:
    try:
        user = User.objects.get(id=user_id)
        style = user.guest_profile.avatar_style
    except (User.DoesNotExist, AttributeError):
        style = "lorelei"
    svg = generate_avatar(seed=user_id, style=style)
    return HttpResponse(svg, content_type="image/svg+xml")
