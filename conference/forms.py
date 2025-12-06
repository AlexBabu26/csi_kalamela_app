from django import forms

from conference.models import (Conference)


class LoginForm(forms.Form):
    phone = forms.CharField(label="Your email", max_length=100)
    password = forms.PasswordInput()


class ConferenceForm(forms.ModelForm):
    class Meta:
        model = Conference
        fields = ['title', 'details',]

        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control',
                                            'placeholder': 'Conference Title'}),
            'details': forms.Textarea(attrs={'class': 'form-control',
                                                 'placeholder': 'Description', 'rows': 3})
        }
