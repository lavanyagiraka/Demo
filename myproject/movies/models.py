import uuid

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Movie(models.Model):
    title = models.CharField(max_length=160)
    description = models.TextField()
    genre = models.CharField(max_length=100)
    language = models.CharField(max_length=80)
    duration_minutes = models.PositiveSmallIntegerField()
    release_date = models.DateField()
    poster_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('title',)

    def __str__(self):
        return self.title


class Theatre(models.Model):
    name = models.CharField(max_length=160)
    location = models.CharField(max_length=160)
    address = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ('name', 'location')
        constraints = [
            models.UniqueConstraint(
                fields=('name', 'location'),
                name='unique_theatre_name_location',
            ),
        ]

    def __str__(self):
        return f'{self.name} - {self.location}'


class Show(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='shows')
    theatre = models.ForeignKey(Theatre, on_delete=models.CASCADE, related_name='shows')
    starts_at = models.DateTimeField()
    ticket_price = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    seat_rows = models.PositiveSmallIntegerField(
        default=8,
        validators=[MinValueValidator(1), MaxValueValidator(26)],
    )
    seats_per_row = models.PositiveSmallIntegerField(
        default=10,
        validators=[MinValueValidator(1), MaxValueValidator(10)],
    )

    class Meta:
        ordering = ('starts_at', 'theatre__name')
        constraints = [
            models.UniqueConstraint(
                fields=('movie', 'theatre', 'starts_at'),
                name='unique_movie_theatre_showtime',
            ),
            models.CheckConstraint(
                condition=models.Q(ticket_price__gte=0),
                name='show_ticket_price_nonnegative',
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(seat_rows__gte=1)
                    & models.Q(seat_rows__lte=26)
                    & models.Q(seats_per_row__gte=1)
                    & models.Q(seats_per_row__lte=10)
                ),
                name='show_seat_layout_positive',
            ),
        ]

    def __str__(self):
        return f'{self.movie} at {self.theatre} ({self.starts_at:%d %b, %I:%M %p})'

    def seat_numbers(self):
        return [
            f'{chr(65 + row)}{number}'
            for row in range(self.seat_rows)
            for number in range(1, self.seats_per_row + 1)
        ]


class Booking(models.Model):
    booking_reference = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='movie_bookings',
    )
    show = models.ForeignKey(Show, on_delete=models.PROTECT, related_name='bookings')
    total_price = models.DecimalField(max_digits=9, decimal_places=2)
    payment_method = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-created_at',)

    def __str__(self):
        return f'{self.booking_reference} - {self.user}'


class BookingSeat(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='booked_seats')
    show = models.ForeignKey(Show, on_delete=models.CASCADE, related_name='reserved_seats')
    seat_number = models.CharField(max_length=4)

    class Meta:
        ordering = ('seat_number',)
        constraints = [
            models.UniqueConstraint(
                fields=('show', 'seat_number'),
                name='unique_seat_per_show',
            ),
        ]

    def __str__(self):
        return f'{self.show} - {self.seat_number}'
