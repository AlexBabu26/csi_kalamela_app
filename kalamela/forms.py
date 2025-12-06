from django import forms
from .models import IndividualEvent, GroupEvent



class IndividualEventForm(forms.ModelForm):
    class Meta:
        model = IndividualEvent
        fields = ['name', 'category', 'description']

    name = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter event name'}))
    category = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter event category', 'required': False}))
    description = forms.CharField(widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Enter event description'}))



class GroupEventForm(forms.ModelForm):
    class Meta:
        model = GroupEvent
        fields = ['name', 'description', 'max_allowed_limit', 'min_allowed_limit']  # Include all the necessary fields

    name = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Enter group event name'}))
    description = forms.CharField(widget=forms.Textarea(attrs={
        'class': 'form-control',
        'rows': 4,
        'placeholder': 'Enter group event description'}))
    max_allowed_limit = forms.IntegerField(widget=forms.NumberInput(attrs={
        'class': 'form-control',
        'placeholder': 'Maximum allowed participants'}))
    min_allowed_limit = forms.IntegerField(widget=forms.NumberInput(attrs={
        'class': 'form-control',
        'placeholder': 'Minimum allowed participants'}))

from auth_app.models import UnitMembers

class UnitMembersForm(forms.ModelForm):
    class Meta:
        model = UnitMembers
        exclude = ['registered_user'] 
        
    def __init__(self, *args, **kwargs):
        super(UnitMembersForm, self).__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})  # Add 'form-control' class to all fields

        # Optional: Add custom classes for specific fields if needed
        self.fields['dob'].widget.attrs.update({'class': 'form-control datepicker'})
        self.fields['gender'].widget.attrs.update({'class': 'form-control selectpicker'})
