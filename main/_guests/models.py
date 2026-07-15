from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError


class MemberType(models.TextChoices):
    GUEST = "guest", "Guest"
    MEMBER = "member", "Member"
    ADMIN = "admin", "Admin"


class GuestProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="guest_profile",
    )
    member_type = models.CharField(
        max_length=10,
        choices=MemberType.choices,
        default=MemberType.GUEST,
    )
    avatar_style = models.CharField(max_length=64, default="lorelei")
    created_at = models.DateTimeField(auto_now_add=True)
    last_seen = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} ({self.member_type})"


class PostVote(models.Model):
    UP = 1
    DOWN = -1
    DIRECTION_CHOICES = [(UP, "Up"), (DOWN, "Down")]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="post_votes",
    )
    post = models.ForeignKey(
        "forum_conversation.Post",
        on_delete=models.CASCADE,
        related_name="votes",
    )
    direction = models.SmallIntegerField(choices=DIRECTION_CHOICES)

    class Meta:
        unique_together = ("user", "post")

    def clean(self):
        if self.direction not in (self.UP, self.DOWN):
            raise ValidationError("Direction must be +1 or -1")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    @classmethod
    def score_for_post(cls, post):
        return (
            cls.objects.filter(post=post).aggregate(score=models.Sum("direction"))[
                "score"
            ]
            or 0
        )

    @classmethod
    def score_for_posts(cls, posts):
        from django.db.models import Sum

        return {
            row["post"]: row["score"]
            for row in cls.objects.filter(post__in=posts)
            .values("post")
            .annotate(score=Sum("direction"))
        }


class ForumTopicTag(models.Model):
    topic = models.ForeignKey(
        "forum_conversation.Topic",
        on_delete=models.CASCADE,
        related_name="tags",
    )
    name = models.CharField(max_length=50)

    class Meta:
        unique_together = ("topic", "name")

    def __str__(self):
        return self.name
