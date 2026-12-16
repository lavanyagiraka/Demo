from django.contrib import admin

from .models import Booking, BookingSeat, Movie, Show, Theatre


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ('title', 'genre', 'language', 'release_date', 'duration_minutes')
    search_fields = ('title', 'genre', 'language')
    list_filter = ('genre', 'language', 'release_date')


@admin.register(Theatre)
class TheatreAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'address')
    search_fields = ('name', 'location')


@admin.register(Show)
class ShowAdmin(admin.ModelAdmin):
    list_display = ('movie', 'theatre', 'starts_at', 'ticket_price')
    list_filter = ('starts_at', 'theatre')
    search_fields = ('movie__title', 'theatre__name', 'theatre__location')


class BookingSeatInline(admin.TabularInline):
    model = BookingSeat
    extra = 0
    readonly_fields = ('show', 'seat_number')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('booking_reference', 'user', 'show', 'total_price', 'payment_method', 'created_at')
    list_filter = ('created_at', 'payment_method')
    search_fields = ('booking_reference', 'user__username', 'show__movie__title')
    readonly_fields = ('booking_reference', 'created_at')
    inlines = (BookingSeatInline,)
