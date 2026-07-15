from django.urls import path, re_path
from . import views

app_name = "blog"

urlpatterns = [
    path("", views.frontpage, name="frontpage"),
    path("new/", views.create_article, name="create_article"),
    path("upload/", views.upload_image, name="upload_image"),
    path("tag/<slug:tag>/", views.by_tag, name="by_tag"),
    path("comment/<slug:slug>/", views.add_comment, name="add_comment"),
    re_path(r"^(?P<slug>[\w-]+)/edit/$", views.edit_article, name="edit_article"),
    re_path(r"^(?P<slug>[\w-]+)/$", views.article_detail, name="article_detail"),
]
