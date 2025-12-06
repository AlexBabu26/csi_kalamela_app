# forms.py
from django import forms
from .models import CustomUser, UnitMembers


class CustomUserForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['first_name',
                  'phone_number',
                  'conference_member_count',
                  'conference_official_count']
        widgets = {
            'first_name' :forms.TextInput(attrs={'class': 'form-control',
                                            'placeholder': 'Enter First Name'}),

            'last_name' :forms.TextInput(attrs={'class': 'form-control',
                                            'placeholder': 'Enter Last Name'}),
            
            'conference_official_count' :forms.NumberInput(attrs={'class': 'form-control',
                                            'placeholder': 'Enter Last Name'}),
            
            'conference_member_count' :forms.NumberInput(attrs={'class': 'form-control',
                                            'placeholder': 'Enter Last Name'}),

            'phone_number': forms.TextInput(attrs={'class': 'form-control',
                                                    'placeholder': 'Phone Number',
                                                    'pattern': '^[6789]\d{9}$',
                                                    'title': 'Please enter a valid 10-digit mobile number starting with 7, 8, or 9.',})                                  
        }


class UnitMemberForm(forms.ModelForm):
    class Meta:
        model = UnitMembers
        fields = ['name', 'gender', 'dob', 'number']


    # def save(self, commit=True):
    #     user = super().save(commit=False)
    #     user.set_password(self.cleaned_data['password'])  # Hash the password
    #     user.username = self.cleaned_data['phone_number']
    #     if commit:
    #         user.save()
    #     return user


# use below code for toggle button, raised an templater load error while running

# from django import forms
# from django.forms.widgets import PasswordInput

# class PasswordInputWithToggle(PasswordInput):
#     template_name = 'widgets/password_input_with_toggle.html'

# class CustomUserForm(forms.ModelForm):
#     phone_number = forms.CharField(label='Enter Phone Number', widget=forms.TextInput(attrs={'class': 'form-control'}))
#     password = forms.CharField(label='Re Type Password', widget=PasswordInputWithToggle(attrs={'class': 'form-control'}))

#     class Meta:
#         model = CustomUser
#         fields = ["phone_number", "password"]
