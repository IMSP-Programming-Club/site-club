from django.http import HttpRequest, HttpResponse, HttpResponseRedirect


# Create your views here.
def redirect(request: HttpRequest) -> HttpResponse:
    return HttpResponseRedirect("https://github.com/IMSP-Programming-Club")
