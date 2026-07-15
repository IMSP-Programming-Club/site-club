from django.core.management.base import BaseCommand
from django.utils.text import slugify
from blog.models import BlogIndex, BlogPost


class Command(BaseCommand):
    help = "Seeds Wagtail blog with sample articles"

    def handle(self, *args, **options):
        blog_index = BlogIndex.objects.first()
        if not blog_index:
            self.stdout.write(
                self.style.ERROR("No BlogIndex page found. Create one via /cms/ first.")
            )
            return

        articles = [
            {
                "title": "Introduction à Rust",
                "intro": "<p>Un langage systèmes moderne, sûr et concurrent.</p>",
                "body": "<p>Rust est un langage de programmation système qui se concentre sur la sécurité, la vitesse et la concurrence. Sans ramasse-miettes, il garantit la sécurité mémoire grâce à son système de ownership.</p><p>Dans cet article, nous explorons les bases du langage et pourquoi il gagne en popularité dans les communautés de développeurs.</p>",
            },
            {
                "title": "Monter son premier serveur Linux",
                "intro": "<p>Les bases pour déployer un serveur à la maison.</p>",
                "body": "<p>Que ce soit pour héberger vos projets personnels ou pour apprendre l'administration système, monter un serveur Linux est une compétence essentielle. De l'installation minimaliste d'Ubuntu Server à la configuration SSH, chaque étape compte.</p><p>Nous verrons aussi comment sécuriser votre serveur avec un firewall, fail2ban, et les bonnes pratiques pour les mises à jour.</p>",
            },
            {
                "title": "WebAssembly : le futur du web ?",
                "intro": "<p>Exécuter du code compilé dans le navigateur à la vitesse native.</p>",
                "body": "<p>WebAssembly (Wasm) est un format d'instructions binaires conçu pour le web. Il permet d'exécuter du code compilé (C, C++, Rust, Go, etc.) dans le navigateur à une vitesse proche du natif.</p><p>Cet article compare Wasm aux approches traditionnelles et explore des cas d'usage concrets comme le gaming, le montage vidéo, et le calcul scientifique dans le navigateur.</p>",
            },
            {
                "title": "Les dessous de l'intelligence artificielle",
                "intro": "<p>Comprendre les mécanismes derrière le buzzword.</p>",
                "body": "<p>L'intelligence artificielle est partout, mais que se cache-t-il vraiment derrière ce terme fourre-tout ? Des réseaux de neurones aux transformers, en passant par l'apprentissage par renforcement, plongeons dans les concepts fondamentaux.</p><p>Pas de panique : nous gardons un niveau accessible, avec des analogies et des exemples concrets.</p>",
            },
            {
                "title": "DIY : Construire son clavier mécanique",
                "intro": "<p>Un guide pas à pas pour un setup unique.</p>",
                "body": "<p>Construire son propre clavier mécanique est un projet gratifiant qui allie soudure, programmation et design. Du choix des switches à la configuration du firmware QMK, chaque décision influence le résultat final.</p><p>Ce guide vous accompagne depuis la sélection des pièces jusqu'à la première frappe.</p>",
            },
        ]

        created = 0
        for data in articles:
            slug = slugify(data["title"])[:255]

            if BlogPost.objects.filter(slug=slug).exists():
                self.stdout.write(f"  Already exists: {data['title']}")
                continue

            blog_post = BlogPost(
                title=data["title"],
                slug=slug,
                intro=data["intro"],
                body=data["body"],
            )
            blog_index.add_child(instance=blog_post)
            blog_post.save_revision().publish()
            created += 1
            self.stdout.write(f"  Created: {data['title']}")

        self.stdout.write(self.style.SUCCESS(f"Done. {created} article(s) created."))
