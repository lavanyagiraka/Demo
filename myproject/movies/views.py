import json

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.views import LoginView, LogoutView
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import BookingRequestForm, PaymentForm, SignUpForm
from .models import Booking, BookingSeat, Movie, Show


def home(request):
    search_query = request.GET.get('q', '').strip()
    movies = Movie.objects.all()
    if search_query:
        movies = movies.filter(
            Q(title__icontains=search_query)
            | Q(genre__icontains=search_query)
            | Q(language__icontains=search_query)
            | Q(description__icontains=search_query)
        )
    return render(request, 'tasks/movieticket.html', {
        'movies': movies,
        'search_query': search_query,
    })


def movie_detail(request, movie_id):
    movie = get_object_or_404(Movie, pk=movie_id)
    shows = (
        movie.shows.filter(starts_at__gte=timezone.now())
        .select_related('theatre')
        .order_by('starts_at', 'theatre__name')
    )
    return render(request, 'movies/movie_detail.html', {'movie': movie, 'shows': shows})


def sign_up(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = SignUpForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Your account is ready. Find your next movie!')
        return redirect('home')
    return render(request, 'movies/signup.html', {'form': form})


class MovieLoginView(LoginView):
    template_name = 'movies/login.html'
    authentication_form = AuthenticationForm
    redirect_authenticated_user = True


class MovieLogoutView(LogoutView):
    next_page = 'home'


def available_seats(show):
    reserved = set(
        BookingSeat.objects.filter(show=show).values_list('seat_number', flat=True)
    )
    return [
        {'number': seat, 'reserved': seat in reserved}
        for seat in show.seat_numbers()
    ]


@login_required
def book_show(request, show_id):
    show = get_object_or_404(
        Show.objects.select_related('movie', 'theatre'),
        pk=show_id,
    )
    if show.starts_at <= timezone.now():
        messages.error(request, 'This show has already started.')
        return redirect('movie-detail', movie_id=show.movie_id)

    seats = available_seats(show)
    choices = [seat['number'] for seat in seats if not seat['reserved']]
    form = BookingRequestForm(
        request.POST or None,
        seat_choices=choices,
    )
    if request.method == 'POST' and form.is_valid():
        selected_seats = form.cleaned_data['seats']
        payment_form = PaymentForm(initial={
            'show_id': show.pk,
            'seats': json.dumps(selected_seats),
            'payment_method': 'demo_upi',
        })
        return render(request, 'movies/payment.html', {
            'show': show,
            'selected_seats': selected_seats,
            'total_price': show.ticket_price * len(selected_seats),
            'payment_form': payment_form,
        })
    return render(request, 'movies/book_show.html', {
        'show': show,
        'seats': seats,
        'form': form,
    })


@login_required
@require_POST
def confirm_booking(request):
    form = PaymentForm(request.POST)
    if not form.is_valid():
        messages.error(request, 'Your payment details were invalid. Please choose seats again.')
        return redirect('home')

    show = get_object_or_404(
        Show.objects.select_related('movie', 'theatre'),
        pk=form.cleaned_data['show_id'],
    )
    selected_seats = form.cleaned_data['seats']
    if show.starts_at <= timezone.now() or any(
        seat not in show.seat_numbers() for seat in selected_seats
    ):
        messages.error(request, 'This show or seat selection is no longer available.')
        return redirect('book-show', show_id=show.pk)

    try:
        with transaction.atomic():
            if BookingSeat.objects.filter(
                show=show,
                seat_number__in=selected_seats,
            ).exists():
                raise IntegrityError('One or more selected seats have just been booked.')
            booking = Booking.objects.create(
                user=request.user,
                show=show,
                total_price=show.ticket_price * len(selected_seats),
                payment_method=form.cleaned_data['payment_method'],
            )
            BookingSeat.objects.bulk_create([
                BookingSeat(booking=booking, show=show, seat_number=seat)
                for seat in selected_seats
            ])
    except IntegrityError:
        messages.error(
            request,
            'Sorry, one or more seats were just booked by someone else. Please select again.',
        )
        return redirect('book-show', show_id=show.pk)

    return render(request, 'movies/confirmation.html', {'booking': booking})


@login_required
def booking_history(request):
    bookings = (
        Booking.objects.filter(user=request.user)
        .select_related('show__movie', 'show__theatre')
        .prefetch_related('booked_seats')
    )
    return render(request, 'movies/booking_history.html', {'bookings': bookings})
