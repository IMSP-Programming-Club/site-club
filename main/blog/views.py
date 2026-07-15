import os
import uuid

from django.conf import settings
from django.http import Http404, HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.utils.text import slugify
from markdown2 import markdown

from blog.models import BlogComment, BlogImage, BlogIndex, BlogPost


def frontpage(request: HttpRequest) -> HttpResponse:
    articles = BlogPost.objects.live().public().order_by("-first_published_at")
    return render(request, "blog/frontpage.html", {"articles": articles})


def by_tag(request: HttpRequest, tag: str) -> HttpResponse:
    articles = (
        BlogPost.objects.live()
        .public()
        .filter(tags__slug=tag)
        .order_by("-first_published_at")
    )
    return render(
        request, "blog/frontpage.html", {"articles": articles, "active_tag": tag}
    )


def article_detail(request: HttpRequest, slug: str) -> HttpResponse:
    try:
        article = BlogPost.objects.live().public().get(slug=slug)
    except BlogPost.DoesNotExist:
        raise Http404

    if article.body_markdown:
        rendered = markdown(
            article.body_markdown,
            extras=["fenced-code-blocks", "tables", "code-friendly"],
        )
    else:
        rendered = article.body

    comments = BlogComment.objects.filter(post=article)
    return render(
        request,
        "blog/blog_post.html",
        {
            "page": article,
            "rendered_body": rendered,
            "comments": comments,
        },
    )


def create_article(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        intro = request.POST.get("intro", "").strip()
        body_md = request.POST.get("body_markdown", "").strip()
        tags_raw = request.POST.get("tags", "").strip()
        if not title:
            return render(request, "blog/create.html", {"error": "Title is required."})
        slug = slugify(title)[:255]
        if BlogPost.objects.filter(slug=slug).exists():
            slug = f"{slug}-{uuid.uuid4().hex[:6]}"

        blog_index = BlogIndex.objects.first()
        if not blog_index:
            return render(
                request,
                "blog/create.html",
                {"error": "No blog index found. Contact an admin."},
            )
        post = BlogPost(
            title=title,
            slug=slug,
            intro=intro,
            body_markdown=body_md,
            body=(
                markdown(
                    body_md, extras=["fenced-code-blocks", "tables", "code-friendly"]
                )
                if body_md
                else ""
            ),
        )
        blog_index.add_child(instance=post)
        if tags_raw:
            post.tags.set([t.strip() for t in tags_raw.split(",") if t.strip()])
        post.save_revision().publish()
        return redirect("blog:article_detail", slug=slug)

    return render(request, "blog/create.html", {"article": None})


def edit_article(request: HttpRequest, slug: str) -> HttpResponse:
    try:
        article = BlogPost.objects.live().public().get(slug=slug)
    except BlogPost.DoesNotExist:
        raise Http404

    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        intro = request.POST.get("intro", "").strip()
        body_md = request.POST.get("body_markdown", "").strip()
        tags_raw = request.POST.get("tags", "").strip()
        if not title:
            return render(
                request,
                "blog/create.html",
                {"error": "Title is required.", "article": article},
            )
        article.title = title
        article.intro = intro
        article.body_markdown = body_md
        article.body = (
            markdown(body_md, extras=["fenced-code-blocks", "tables", "code-friendly"])
            if body_md
            else ""
        )
        if tags_raw:
            article.tags.set([t.strip() for t in tags_raw.split(",") if t.strip()])
        article.save()
        article.save_revision().publish()
        return redirect("blog:article_detail", slug=article.slug)

    return render(request, "blog/create.html", {"article": article})


def upload_image(request: HttpRequest) -> JsonResponse:
    if request.method != "POST" or not request.FILES.get("image"):
        return JsonResponse({"error": "No image provided."}, status=400)

    image_file = request.FILES["image"]
    ext = os.path.splitext(image_file.name)[1]
    filename = f"{uuid.uuid4().hex}{ext}"
    upload_dir = os.path.join(settings.MEDIA_ROOT, "blog", "images")
    os.makedirs(upload_dir, exist_ok=True)
    path = os.path.join(upload_dir, filename)

    with open(path, "wb") as f:
        for chunk in image_file.chunks():
            f.write(chunk)

    url = f"{settings.MEDIA_URL}blog/images/{filename}"

    post_id = request.POST.get("post_id")
    if post_id:
        try:
            post = BlogPost.objects.get(id=post_id)
            BlogImage.objects.create(post=post, image=f"blog/images/{filename}")
        except BlogPost.DoesNotExist:
            pass

    return JsonResponse({"url": url})


def add_comment(request: HttpRequest, slug: str) -> HttpResponse:
    try:
        post = BlogPost.objects.live().public().get(slug=slug)
    except BlogPost.DoesNotExist:
        raise Http404

    if request.method == "POST":
        content = request.POST.get("content", "").strip()
        parent_id = request.POST.get("parent_id")
        if not content:
            return redirect("blog:article_detail", slug=slug)

        parent = None
        if parent_id:
            try:
                parent = BlogComment.objects.get(id=parent_id, post=post)
            except BlogComment.DoesNotExist:
                pass

        BlogComment.objects.create(
            post=post,
            author=request.user,
            content=content,
            parent=parent,
        )

    return redirect("blog:article_detail", slug=slug)
