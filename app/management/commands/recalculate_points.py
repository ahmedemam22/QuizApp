from django.core.management.base import BaseCommand

from app.models import User
from app.points import update_points


class Command(BaseCommand):
    help = "Rebuild every user's points from their saved quiz answers."

    def handle(self, *args, **options):
        for user in User.objects.all():
            old = user.points
            new = update_points(user)
            if old != new:
                self.stdout.write(f"{user.username}: {old} -> {new}")
        self.stdout.write("Done")
