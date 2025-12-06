from django.contrib import admin
from .models import *

# Register your models here.

admin.site.register(CustomUser)
admin.site.register(ClergyDistrict)
admin.site.register(UnitName)
admin.site.register(UnitRegistrationData)

