from django.test import TestCase, SimpleTestCase
from django.urls import reverse
from django.template.loader import get_template


class URLTests(SimpleTestCase):
    def test_blog_url_reverse(self):
        self.assertEqual(reverse("blog:frontpage"), "/blog/")


class TemplateTests(SimpleTestCase):
    def test_frontpage_template_loads(self):
        t = get_template("blog/frontpage.html")
        self.assertIn("blog/frontpage.html", t.template.name)


class PageTests(TestCase):
    def test_blog_page_returns_200(self):
        response = self.client.get("/blog/")
        self.assertEqual(response.status_code, 200)
