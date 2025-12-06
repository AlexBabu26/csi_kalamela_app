
from django.db import models

from auth_app.models import (
    CustomUser,
    UnitMembers
)
# Create your models here.


class ConferenceRegistrationData(models.Model):
    district_official = models.ForeignKey(CustomUser,
                                          on_delete=models.CASCADE)
    status = models.CharField(max_length=100)


class Conference(models.Model):
    title = models.CharField(max_length=100)
    details = models.TextField()
    added_on = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.title} : {self.district_official.first_name}"


class ConferenceDelegate(models.Model):
    conference = models.ForeignKey(Conference,
                                   on_delete=models.CASCADE)
    officials = models.ForeignKey(CustomUser,
                                  on_delete=models.CASCADE)
    members = models.ForeignKey(UnitMembers,
                                on_delete=models.CASCADE,
                                null = True)

    def __str__(self):
        return f"{self.conference.title} : {self.officials.first_name}"


class ConferencePayment(models.Model):
    conference = models.ForeignKey(Conference,
                                   on_delete=models.CASCADE)
    amount_to_pay = models.DecimalField(max_digits=10,
                                        decimal_places=2,
                                        null=True)
    uploaded_by = models.ForeignKey(CustomUser,
                                    on_delete=models.CASCADE,
                                    null=True)
    proof = models.ImageField(upload_to='uploads/%Y/%m/%d/', null=True)
    date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length = 20,
                              null = True)

    def __str__(self):
        return f"{self.conference.title} : {self.uploaded_by.first_name}"
