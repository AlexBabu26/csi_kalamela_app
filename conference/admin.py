from django.contrib import admin
from conference.models import (Conference,
                               ConferenceDelegate,
                               ConferencePayment)
# Register your models here.

admin.site.register(Conference)
admin.site.register(ConferenceDelegate)
admin.site.register(ConferencePayment)
