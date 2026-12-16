from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Booking, BookingSeat, Movie, Show, Theatre


class MovieBookingTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='movie_fan', password='StrongPass123!')
        self.movie = Movie.objects.create(
            title='Sample Film',
            description='A sample movie for booking tests.',
            genre='Drama',
            language='English',
            duration_minutes=120,
            release_date=timezone.localdate(),
        )
        self.theatre = Theatre.objects.create(name='Central Cinema', location='Downtown')
        self.show = Show.objects.create(
            movie=self.movie,
            theatre=self.theatre,
            starts_at=timezone.now() + timedelta(days=1),
            ticket_price=Decimal('250.00'),
            seat_rows=2,
            seats_per_row=3,
        )

    def test_homepage_lists_movies_and_searches(self):
        response = self.client.get(reverse('home'), {'q': 'Sample'})
        self.assertContains(response, 'Sample Film')
        self.assertEqual(response.context['movies'].count(), 1)

    def test_booking_requires_authentication(self):
        response = self.client.get(reverse('book-show', args=[self.show.pk]))
        self.assertRedirects(
            response,
            f'{reverse("login")}?next={reverse("book-show", args=[self.show.pk])}',
        )

    def test_registration_creates_and_authenticates_user(self):
        response = self.client.post(reverse('signup'), {
            'username': 'new_movie_fan',
            'email': 'new@example.com',
            'password1': 'A-Strong-Password-837!',
            'password2': 'A-Strong-Password-837!',
        })
        self.assertRedirects(response, reverse('home'))
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_booking_confirms_and_saves_seats(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('book-show', args=[self.show.pk]), {
            'ticket_count': '2',
            'seats': ['A1', 'A2'],
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'A1')

        payment_form = response.context['payment_form']
        response = self.client.post(reverse('confirm-booking'), {
            'show_id': payment_form['show_id'].value(),
            'seats': payment_form['seats'].value(),
            'payment_method': 'demo_upi',
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Booking.objects.count(), 1)
        self.assertEqual(BookingSeat.objects.count(), 2)
        self.assertEqual(Booking.objects.get().total_price, Decimal('500.00'))

    def test_cannot_book_a_seat_twice_for_the_same_show(self):
        self.client.force_login(self.user)
        BookingSeat.objects.create(
            booking=Booking.objects.create(
                user=self.user,
                show=self.show,
                total_price=Decimal('250.00'),
                payment_method='demo_upi',
            ),
            show=self.show,
            seat_number='A1',
        )
        response = self.client.post(reverse('book-show', args=[self.show.pk]), {
            'ticket_count': '1',
            'seats': ['A1'],
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'A1', html=False)
        self.assertFalse(response.context['form'].is_valid())

    def test_confirmation_rejects_a_seat_reserved_after_selection(self):
        other_user = User.objects.create_user(username='other_fan', password='StrongPass123!')
        booking = Booking.objects.create(
            user=other_user,
            show=self.show,
            total_price=Decimal('250.00'),
            payment_method='demo_upi',
        )
        BookingSeat.objects.create(booking=booking, show=self.show, seat_number='A1')
        self.client.force_login(self.user)

        response = self.client.post(reverse('confirm-booking'), {
            'show_id': self.show.pk,
            'seats': '["A1"]',
            'payment_method': 'demo_upi',
        })

        self.assertRedirects(response, reverse('book-show', args=[self.show.pk]), fetch_redirect_response=False)
        self.assertEqual(Booking.objects.count(), 1)
