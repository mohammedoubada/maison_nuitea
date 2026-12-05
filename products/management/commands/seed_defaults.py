from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Commande conservée pour la compatibilité du déploiement.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Aucune donnée prédéfinie de couleur ou taille.'))
