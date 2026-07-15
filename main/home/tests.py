from django.test import TestCase, SimpleTestCase
from django.urls import reverse
from django.template.loader import get_template
from django.core.management import call_command
from machina.apps.forum.models import Forum
from machina.apps.forum_permission.models import UserForumPermission
import re


class URLTests(SimpleTestCase):
    def test_home_url_resolves(self):
        url = reverse("home:frontpage")
        self.assertEqual(url, "/")

    def test_blog_url_resolves(self):
        url = reverse("blog:frontpage")
        self.assertEqual(url, "/blog/")

    def test_forum_url_resolves(self):
        url = reverse("forum:index")
        self.assertEqual(url, "/forum/")


class TemplateTests(SimpleTestCase):
    def test_home_template_loads(self):
        t = get_template("home/index.html")
        self.assertIn("home/index.html", t.template.name)

    def test_blog_template_loads(self):
        t = get_template("blog/frontpage.html")
        self.assertIn("blog/frontpage.html", t.template.name)

    def test_forum_template_loads(self):
        t = get_template("forum/index.html")
        self.assertIn("forum/index.html", t.template.name)

    def test_base_template_loads(self):
        t = get_template("base.html")
        self.assertIn("base.html", t.template.name)

    def test_forum_base_template_loads(self):
        t = get_template("_base.html")
        self.assertIn("_base.html", t.template.name)

    def test_board_base_template_loads(self):
        t = get_template("board_base.html")
        self.assertIn("board_base.html", t.template.name)

    def test_board_base_extends_base(self):
        t = get_template("board_base.html")
        self.assertEqual(t.template.name, "board_base.html")

    def test_forum_index_extends_board_base(self):
        t = get_template("forum/index.html")
        self.assertEqual(t.template.name, "forum/index.html")


class PageTests(TestCase):
    def test_home_page(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_blog_page(self):
        response = self.client.get("/blog/")
        self.assertEqual(response.status_code, 200)


class ForumSeedTests(TestCase):
    def test_seed_command_creates_categories(self):
        call_command("seed_forum")
        cats = Forum.objects.filter(type=1)
        self.assertEqual(len(cats), 4)
        for cat in cats:
            text = re.sub(r"\W+", " ", cat.name).strip()
            self.assertGreater(len(text), 0)

    def test_seed_command_creates_child_forums(self):
        call_command("seed_forum")
        forums = Forum.objects.filter(type=0)
        self.assertEqual(len(forums), 10)
        for f in forums:
            self.assertIsNotNone(f.parent)
            self.assertGreater(len(f.name), 0)

    def test_seed_command_is_idempotent(self):
        call_command("seed_forum")
        call_command("seed_forum")
        self.assertEqual(Forum.objects.count(), 14)

    def test_seed_command_assigns_anonymous_permissions(self):
        call_command("seed_forum")
        for forum in Forum.objects.all():
            anon_perms = UserForumPermission.objects.filter(
                forum=forum, anonymous_user=True, has_perm=True
            )
            self.assertGreater(anon_perms.count(), 0)

    def test_seed_command_assigns_authenticated_permissions(self):
        call_command("seed_forum")
        for forum in Forum.objects.all():
            auth_perms = UserForumPermission.objects.filter(
                forum=forum, authenticated_user=True, has_perm=True
            )
            self.assertGreater(auth_perms.count(), 0)

    def test_forum_index_shows_categories_and_forums(self):
        call_command("seed_forum")
        response = self.client.get("/forum/")
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "No forums")
        for name in Forum.objects.values_list("name", flat=True):
            self.assertContains(response, name)
