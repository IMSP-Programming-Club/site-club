from django.core.management.base import BaseCommand
from machina.apps.forum.models import Forum
from machina.apps.forum_permission.models import ForumPermission, UserForumPermission


FORUM_CAT = 1
FORUM_POST = 0
ANONYMOUS_PERMS = [
    "can_see_forum",
    "can_read_forum",
    "can_start_new_topics",
    "can_reply_to_topics",
    "can_post_without_approval",
    "can_edit_own_posts",
    "can_delete_own_posts",
    "can_create_polls",
    "can_vote_in_polls",
    "can_attach_file",
    "can_download_file",
]


class Command(BaseCommand):
    help = "Seeds the forum with categories and default anonymous permissions"

    def add_arguments(self, parser):
        parser.add_argument(
            "--force",
            action="store_true",
            help="Delete existing forums before seeding",
        )

    def handle(self, *args, **options):
        if options["force"]:
            Forum.objects.all().delete()
            UserForumPermission.objects.all().delete()
            self.stdout.write("Deleted existing forums and permissions")

        if Forum.objects.exists():
            self.stdout.write("Forums already exist, skipping (use --force to re-seed)")
            return

        perm_map = {p.codename: p for p in ForumPermission.objects.all()}

        categories = [
            (
                "💬 General",
                "Discussions générales, présentations, et tout ce qui ne rentre pas dans les autres catégories",
                [
                    "Présentations",
                    "Discussions",
                ],
            ),
            (
                "💻 Code",
                "Programmation, développement web, scripts, et questions techniques",
                [
                    "ML",
                    "hacking",
                    "web dev",
                ],
            ),
            (
                "🖥️ Hardware",
                "Ordinateurs, périphériques, réseaux, et tout ce qui est tangible",
                [
                    "Linux",
                    "gaming",
                    "Configurations",
                ],
            ),
            (
                "🚀 Projets",
                "Annonces, collaborations, et suivi des projets du club",
                [
                    "annonces",
                    "collab",
                ],
            ),
        ]

        for name, desc, children in categories:
            cat = Forum.objects.create(
                name=name,
                type=FORUM_CAT,
                description=desc,
            )
            self._assign_perms(perm_map, cat, anonymous_user=True)
            self._assign_perms(perm_map, cat, authenticated_user=True)
            self.stdout.write(f"  Created category: {cat.name}")

            for child_name in children:
                child = Forum.objects.create(
                    name=child_name,
                    type=FORUM_POST,
                    parent=cat,
                )
                self._assign_perms(perm_map, child, anonymous_user=True)
                self._assign_perms(perm_map, child, authenticated_user=True)
                self.stdout.write(f"    → {child.name}")

        self.stdout.write(
            self.style.SUCCESS(f"Seeded {len(categories)} forum categories")
        )

    def _assign_perms(self, perm_map, forum, **target_kwargs):
        for codename in ANONYMOUS_PERMS:
            perm = perm_map.get(codename)
            if not perm:
                continue
            UserForumPermission.objects.create(
                permission=perm,
                forum=forum,
                has_perm=True,
                **target_kwargs,
            )
