from django.contrib import admin
from . models import *

# Register your models here.

admin.site.register(IndividualEvent)
admin.site.register(GroupEvent)
admin.site.register(IndividualEventParticipation)
admin.site.register(GroupEventParticipation)