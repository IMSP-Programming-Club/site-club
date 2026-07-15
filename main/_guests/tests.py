from django.test import SimpleTestCase, TestCase, RequestFactory, Client
from django.contrib.auth.models import AnonymousUser, User
from .utils import generate_username, generate_avatar
from .services import create_guest
from .models import GuestProfile, PostVote, ForumTopicTag
from .middleware import GuestMiddleWare
from machina.apps.forum.models import Forum
from machina.apps.forum_conversation.models import Topic, Post


class GenerateUsernameTests(SimpleTestCase):
    def test_returns_string(self):
        result = generate_username()
        self.assertIsInstance(result, str)

    def test_not_empty(self):
        result = generate_username()
        self.assertGreater(len(result), 0)

    def test_has_two_hyphens(self):
        result = generate_username()
        self.assertEqual(result.count("-"), 2)

    def test_all_parts_nonempty(self):
        result = generate_username()
        parts = result.split("-")
        self.assertEqual(len(parts), 3)
        for part in parts:
            self.assertGreater(len(part), 0)

    def test_no_leading_trailing_whitespace(self):
        result = generate_username()
        self.assertEqual(result, result.strip())

    def test_multiple_calls_produce_different_results(self):
        results = {generate_username() for _ in range(10)}
        self.assertGreater(len(results), 1)


class GenerateAvatarTests(SimpleTestCase):
    def test_returns_string(self):
        result = generate_avatar(seed="test", style="lorelei")
        self.assertIsInstance(result, str)

    def test_returns_svg(self):
        result = generate_avatar(seed="test", style="lorelei")
        self.assertTrue(result.startswith("<svg") or "<svg" in result)

    def test_not_empty(self):
        result = generate_avatar(seed="test", style="lorelei")
        self.assertGreater(len(result), 0)

    def test_different_seed_gives_different_output(self):
        r1 = generate_avatar(seed="abc", style="lorelei")
        r2 = generate_avatar(seed="xyz", style="lorelei")
        self.assertNotEqual(r1, r2)

    def test_numeric_seed_works(self):
        result = generate_avatar(seed=42, style="lorelei")
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)


class CreateGuestTests(TestCase):
    def test_creates_user_with_username(self):
        user = create_guest()
        self.assertIsInstance(user.username, str)
        self.assertGreater(len(user.username), 0)

    def test_creates_guest_profile(self):
        user = create_guest()
        self.assertTrue(hasattr(user, "guest_profile"))
        self.assertIsInstance(user.guest_profile, GuestProfile)

    def test_profile_has_avatar_style(self):
        user = create_guest()
        self.assertIsInstance(user.guest_profile.avatar_style, str)
        self.assertGreater(len(user.guest_profile.avatar_style), 0)

    def test_profile_member_type_defaults_to_guest(self):
        user = create_guest()
        self.assertEqual(user.guest_profile.member_type, "guest")

    def test_creates_new_user_each_call(self):
        u1 = create_guest()
        u2 = create_guest()
        self.assertNotEqual(u1.id, u2.id)

    def test_user_cannot_login(self):
        user = create_guest()
        self.assertFalse(user.has_usable_password())


class GuestMiddlewareTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.get_response = lambda req: req
        self.middleware = GuestMiddleWare(self.get_response)

    def _make_request(self, session_data=None):
        request = self.factory.get("/")
        request.user = AnonymousUser()
        request.session = {}
        if session_data:
            request.session.update(session_data)
        return request

    def test_sets_user_on_anonymous_request(self):
        request = self._make_request()
        self.middleware(request)
        self.assertIsNotNone(request.user)
        self.assertIsInstance(request.user, User)

    def test_stores_guest_id_in_session(self):
        request = self._make_request()
        self.middleware(request)
        self.assertIn(GuestMiddleWare.SESSION_KEY, request.session)
        self.assertEqual(
            request.session[GuestMiddleWare.SESSION_KEY], str(request.user.id)
        )

    def test_reuses_existing_guest_on_second_request(self):
        request1 = self._make_request()
        self.middleware(request1)
        guest_id = request1.session[GuestMiddleWare.SESSION_KEY]

        request2 = self._make_request(
            session_data={GuestMiddleWare.SESSION_KEY: guest_id}
        )
        self.middleware(request2)
        self.assertEqual(str(request2.user.id), guest_id)

    def test_creates_new_guest_if_session_guest_deleted(self):
        request1 = self._make_request()
        self.middleware(request1)
        guest_id = request1.session[GuestMiddleWare.SESSION_KEY]
        User.objects.all().delete()

        request2 = self._make_request(
            session_data={GuestMiddleWare.SESSION_KEY: guest_id}
        )
        self.middleware(request2)
        self.assertIsNotNone(request2.user)
        self.assertNotEqual(str(request2.user.id), guest_id)

    def test_skips_guest_for_authenticated_user(self):
        request = self.factory.get("/")
        request.user = User(username="realuser")
        request.session = {}
        self.middleware(request)
        self.assertIsInstance(request.user, User)

    def test_guest_has_profile_with_avatar_style(self):
        request = self._make_request()
        self.middleware(request)
        self.assertTrue(hasattr(request.user, "guest_profile"))
        self.assertGreater(len(request.user.guest_profile.avatar_style), 0)

    def test_guest_is_authenticated(self):
        request = self._make_request()
        self.middleware(request)
        self.assertTrue(request.user.is_authenticated)


class GuestSessionPersistenceTests(TestCase):
    def test_guest_survives_page_reload(self):
        client = Client()

        client.get("/")
        session1 = client.session
        guest_id = session1.get(GuestMiddleWare.SESSION_KEY)
        self.assertIsNotNone(guest_id)
        self.assertEqual(User.objects.count(), 1)

        client.get("/")
        session2 = client.session
        self.assertEqual(session2.get(GuestMiddleWare.SESSION_KEY), guest_id)
        self.assertEqual(User.objects.count(), 1)


def test_create_guest_benchmark(benchmark, db):
    result = benchmark(create_guest)
    assert isinstance(result, User)


class PostVoteTests(TestCase):
    def setUp(self):
        self.user1 = create_guest()
        self.user2 = create_guest()
        self.forum = Forum.objects.create(name="test-forum", type=0)
        self.topic = Topic.objects.create(
            forum=self.forum,
            poster=self.user1,
            subject="Test topic",
            type=0,
            status=0,
        )
        self.post = Post.objects.create(
            topic=self.topic,
            poster=self.user1,
            subject="Test post",
            content="Hello",
        )

    def test_upvote(self):
        vote = PostVote.objects.create(user=self.user1, post=self.post, direction=1)
        self.assertEqual(vote.direction, 1)

    def test_downvote(self):
        vote = PostVote.objects.create(user=self.user1, post=self.post, direction=-1)
        self.assertEqual(vote.direction, -1)

    def test_score_starts_at_zero(self):
        self.assertEqual(PostVote.score_for_post(self.post), 0)

    def test_score_with_upvotes(self):
        PostVote.objects.create(user=self.user1, post=self.post, direction=1)
        PostVote.objects.create(user=self.user2, post=self.post, direction=1)
        self.assertEqual(PostVote.score_for_post(self.post), 2)

    def test_score_with_downvotes(self):
        PostVote.objects.create(user=self.user1, post=self.post, direction=-1)
        self.assertEqual(PostVote.score_for_post(self.post), -1)

    def test_score_mixed(self):
        PostVote.objects.create(user=self.user1, post=self.post, direction=1)
        PostVote.objects.create(user=self.user2, post=self.post, direction=-1)
        self.assertEqual(PostVote.score_for_post(self.post), 0)

    def test_one_vote_per_user_per_post(self):
        PostVote.objects.create(user=self.user1, post=self.post, direction=1)
        with self.assertRaises(Exception):
            PostVote.objects.create(user=self.user1, post=self.post, direction=-1)

    def test_user_can_change_vote(self):
        v = PostVote.objects.create(user=self.user1, post=self.post, direction=1)
        v.direction = -1
        v.save()
        self.assertEqual(PostVote.score_for_post(self.post), -1)

    def test_user_can_delete_vote(self):
        PostVote.objects.create(user=self.user1, post=self.post, direction=1)
        PostVote.objects.filter(user=self.user1, post=self.post).delete()
        self.assertEqual(PostVote.score_for_post(self.post), 0)

    def test_score_for_posts_batch(self):
        post2 = Post.objects.create(
            topic=self.topic,
            poster=self.user2,
            subject="Post 2",
            content="World",
        )
        PostVote.objects.create(user=self.user1, post=self.post, direction=1)
        PostVote.objects.create(user=self.user2, post=post2, direction=-1)
        scores = PostVote.score_for_posts([self.post, post2])
        self.assertEqual(scores[self.post.id], 1)
        self.assertEqual(scores[post2.id], -1)


class ForumTopicTagTests(TestCase):
    def setUp(self):
        self.user1 = create_guest()
        self.forum = Forum.objects.create(name="test-forum", type=0)
        self.topic = Topic.objects.create(
            forum=self.forum,
            poster=self.user1,
            subject="Tagged topic",
            type=0,
            status=0,
        )

    def test_create_tag(self):
        tag = ForumTopicTag.objects.create(topic=self.topic, name="python")
        self.assertEqual(tag.name, "python")

    def test_unique_together(self):
        ForumTopicTag.objects.create(topic=self.topic, name="python")
        with self.assertRaises(Exception):
            ForumTopicTag.objects.create(topic=self.topic, name="python")

    def test_topic_has_tags(self):
        ForumTopicTag.objects.create(topic=self.topic, name="python")
        ForumTopicTag.objects.create(topic=self.topic, name="django")
        self.assertEqual(self.topic.tags.count(), 2)

    def test_different_topics_can_have_same_tag(self):
        topic2 = Topic.objects.create(
            forum=self.forum,
            poster=self.user1,
            subject="Other topic",
            type=0,
            status=0,
        )
        ForumTopicTag.objects.create(topic=self.topic, name="python")
        ForumTopicTag.objects.create(topic=topic2, name="python")
        self.assertEqual(ForumTopicTag.objects.filter(name="python").count(), 2)
