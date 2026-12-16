import json

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def clean_email(self):
        email = self.cleaned_data['email'].strip()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email


class BookingRequestForm(forms.Form):
    ticket_count = forms.TypedChoiceField(
        choices=[(count, str(count)) for count in range(1, 11)],
        coerce=int,
        label='Number of tickets',
    )
    seats = forms.MultipleChoiceField(
        choices=(),
        widget=forms.CheckboxSelectMultiple,
        label='Choose your seats',
        error_messages={'required': 'Please choose at least one seat.'},
    )

    def __init__(self, *args, seat_choices=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['seats'].choices = [(seat, seat) for seat in seat_choices]

    def clean(self):
        cleaned_data = super().clean()
        ticket_count = cleaned_data.get('ticket_count')
        seats = cleaned_data.get('seats', [])
        if ticket_count and seats and len(seats) != ticket_count:
            self.add_error('seats', f'Choose exactly {ticket_count} seat(s).')
        if len(seats) != len(set(seats)):
            self.add_error('seats', 'A seat can only be selected once.')
        return cleaned_data


class PaymentForm(forms.Form):
    show_id = forms.IntegerField(widget=forms.HiddenInput)
    seats = forms.CharField(widget=forms.HiddenInput)
    payment_method = forms.ChoiceField(
        choices=(('demo_upi', 'Demo UPI'), ('demo_card', 'Demo card')),
        widget=forms.RadioSelect,
        initial='demo_upi',
    )

    def clean_seats(self):
        value = self.cleaned_data['seats']
        try:
            seats = json.loads(value)
        except (TypeError, ValueError) as error:
            raise forms.ValidationError('The selected seats are invalid.') from error
        if (
            not isinstance(seats, list)
            or not seats
            or len(seats) > 10
            or any(not isinstance(seat, str) for seat in seats)
            or len(seats) != len(set(seats))
        ):
            raise forms.ValidationError('The selected seats are invalid.')
        return seats
