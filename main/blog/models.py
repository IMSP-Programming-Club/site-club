from django.conf import settings
from django.db import models
from markdown2 import Markdown
from mptt.models import MPTTModel, TreeForeignKey
from taggit.managers import TaggableManager
from wagtail import fields
from wagtail.admin.panels import FieldPanel
from wagtail.models import Page
from wagtail.search import index

_markdowner = Markdown(extras=["fenced-code-blocks", "tables", "code-friendly"])


class BlogIndex(Page):
    subpage_types = ["blog.BlogPost"]

    content_panels = Page.content_panels + []


class BlogPost(Page):
    intro = models.TextField(blank=True)
    body = fields.RichTextField(blank=True)
    body_markdown = models.TextField(blank=True)
    tags = TaggableManager(blank=True)

    search_fields = Page.search_fields + [
        index.SearchField("intro"),
        index.SearchField("body"),
        index.SearchField("body_markdown"),
    ]

    content_panels = Page.content_panels + [
        FieldPanel("intro"),
        FieldPanel("body"),
        FieldPanel("tags"),
    ]

    parent_page_types = ["blog.BlogIndex"]

    def get_absolute_url(self):
        return f"/blog/{self.slug}/"


class BlogImage(models.Model):
    post = models.ForeignKey(
        BlogPost, on_delete=models.CASCADE, null=True, blank=True, related_name="images"
    )
    image = models.ImageField(upload_to="blog/images/")
    uploaded_at = models.DateTimeField(auto_now_add=True)


class BlogComment(MPTTModel):
    post = models.ForeignKey(
        BlogPost, on_delete=models.CASCADE, related_name="comments"
    )
    parent = TreeForeignKey(
        "self", on_delete=models.CASCADE, null=True, blank=True, related_name="replies"
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="blog_comments"
    )
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class MPTTMeta:
        order_insertion_by = ["created_at"]

    def __str__(self):
        return f"{self.author.username} on {self.post.title}"

    @property
    def rendered_content(self):
        return _markdowner.convert(self.content)
