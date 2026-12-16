# ReelRush Movie Ticket Booking

A Django and SQLite movie-ticket booking application with Django authentication, an interactive seat map, simulated payment, booking history, and Django admin management.

## Requirements

- Python 3.10 or later
- Django (install from `requirements.txt`)

SQLite is included with Python; no separate database server is needed.

## Run from the project directory

Open PowerShell in this directory (`myproject`) and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_movies
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/` for the public site and `http://127.0.0.1:8000/admin/` for administration. On Windows, if script activation is restricted, use `.venv\Scripts\python.exe` instead of activating the environment.

## First use

1. Register an account from the site or sign in.
2. Select a movie, theatre, and upcoming showtime.
3. Choose a ticket count and exactly that many available seats.
4. Review the total and select Demo UPI or Demo card. This is a simulation: it never collects payment credentials or charges money.
5. View the confirmed booking from **My bookings**.
6. In `/admin/`, add or update movies and theatres, schedule shows, and review bookings. A movie needs a show and a theatre before users can reserve seats.

`python manage.py seed_movies` creates a few fictional sample movies, theatres, and future showtimes. The command can be run again safely.

## Project structure

```text
myproject/
├── manage.py
├── requirements.txt
├── README.md
├── db.sqlite3
├── config/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── movies/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── migrations/                    # schema migration history
│   │   ├── __init__.py
│   │   ├── 0001_initial.py
│   │   └── 0002_remove_show_show_seat_layout_positive_and_more.py
│   ├── urls.py
│   ├── views.py
│   ├── management/
│   │   ├── __init__.py
│   │   └── commands/
│   │       ├── __init__.py
│   │       └── seed_movies.py
│   ├── templates/movies/
│   │   ├── base.html
│   │   ├── movie_detail.html
│   │   ├── book_show.html
│   │   ├── payment.html
│   │   ├── confirmation.html
│   │   ├── booking_history.html
│   │   ├── login.html
│   │   └── signup.html
│   └── static/movies/
│       ├── css/site.css
│       └── js/booking.js
├── tasks/
│   └── movieticket.html
├── tasks/
│   ├── urls.py
│   ├── views.py
│   ├── templates/tasks/
│   └── static/tasks/pdfs/             # subject study notes
└── students/                          # existing app, retained under /students/
```

`config/` contains the Django project settings and ASGI/WSGI entry points. Run
management commands from the project root (the directory containing
`manage.py`); the default settings module is `config.settings`.

The original `students` app and its templates are retained; only the root URL now displays the movie catalogue.

## Booking integrity

Seat availability is recalculated on the server when a booking is confirmed. `BookingSeat` has a database uniqueness constraint on `(show, seat_number)`, so the same seat cannot be committed twice for one show even if two users submit at nearly the same time. Booking and seat creation run inside a database transaction. Price totals are calculated by the server from the show price and confirmed seat count.

## Tests

```powershell
python manage.py test movies
```

The tests cover movie search, login-required booking, confirmation and pricing, plus exclusion of already reserved seats. The project is intended for local/demo use; configure production secrets, allowed hosts, HTTPS, static-file serving, and a real payment provider before deployment.
