from django.http import HttpRequest, HttpResponse
from django.shortcuts import render


# Create your views here.
def story(request: HttpRequest) -> HttpResponse:
    return render(request, "logs/index.html")
