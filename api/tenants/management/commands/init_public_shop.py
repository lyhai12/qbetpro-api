from common.constants import REGIONS
from django.core.management.base import BaseCommand
from shop.models import Shop


class Command(BaseCommand):
    help = "Creates public tenant"

    def handle(self, *args, **options):
        # create public shop if not present
        name = "public"
        min_stake = 10
        max_stake = 100
        region = REGIONS[0]
        if Shop.objects.filter(name=name).exists():
            return
        Shop.objects.create(
            name=name, min_stake=min_stake, max_stake=max_stake, region=region
        )
