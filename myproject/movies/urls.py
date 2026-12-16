from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('movies/<int:movie_id>/', views.movie_detail, name='movie-detail'),
    path('signup/', views.sign_up, name='signup'),
    path('login/', views.MovieLoginView.as_view(), name='login'),
    path('logout/', views.MovieLogoutView.as_view(), name='logout'),
    path('shows/<int:show_id>/book/', views.book_show, name='book-show'),
    path('booking/confirm/', views.confirm_booking, name='confirm-booking'),
    path('bookings/', views.booking_history, name='booking-history'),
]
