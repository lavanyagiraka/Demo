from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from movies.models import Movie, Show, Theatre


class Command(BaseCommand):
    help = 'Add a small set of sample movies, theatres, and future shows.'

    def handle(self, *args, **options):
        movie_data = [
            {
                'title': 'Midnight in Mumbai',
                'genre': 'Drama / Romance',
                'language': 'Hindi',
                'duration_minutes': 132,
                'description': 'A chance encounter turns one unforgettable night into a new beginning.',
            },
            {
                'title': 'The Last Orbit',
                'genre': 'Science Fiction / Adventure',
                'language': 'English',
                'duration_minutes': 145,
                'description': 'A small crew races against time on a mission beyond the edge of known space.',
            },
            {
                'title': 'Monsoon Express',
                'genre': 'Comedy / Family',
                'language': 'Tamil',
                'duration_minutes': 118,
                'description': 'A family road trip gets delightfully complicated when the monsoon arrives.',
            },
        ]
        movies = []
        for data in movie_data:
            movie, _ = Movie.objects.get_or_create(
                title=data['title'],
                defaults={
                    **data,
                    'release_date': timezone.localdate() - timedelta(days=14),
                },
            )
            movies.append(movie)

        theatres = []
        for name, location in (
            ('Starlight Cinemas', 'Bandra'),
            ('Grand Screen', 'Andheri'),
        ):
            theatre, _ = Theatre.objects.get_or_create(name=name, location=location)
            theatres.append(theatre)

        start = timezone.now() + timedelta(days=1)
        for movie_index, movie in enumerate(movies):
            for theatre_index, theatre in enumerate(theatres):
                Show.objects.get_or_create(
                    movie=movie,
                    theatre=theatre,
                    starts_at=start.replace(
                        hour=14 + theatre_index * 3,
                        minute=0,
                        second=0,
                        microsecond=0,
                    ) + timedelta(days=movie_index),
                    defaults={
                        'ticket_price': Decimal('250.00') + Decimal(theatre_index * 50),
                    },
                )

        self.stdout.write(self.style.SUCCESS('Sample movies, theatres, and shows are ready.'))
