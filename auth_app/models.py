from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager

# Create your models here.
class ClergyDistrict(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class UnitName(models.Model):
    clergy_district = models.ForeignKey(ClergyDistrict, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.clergy_district.name}  : {self.name}"


class CustomUserManager(BaseUserManager):
    USER_CHOICES = (
        ("1", "Admin"),
        ("2", "Regd_Unit"),
    )

    def create_user(
        self,
        first_name,
        last_name,
        email,
        username,
        user_type,
        profile_pic,
        password=None,
    ):
        if not email:
            raise ValueError("The Email Must be set")
        email = self.normalize_email(email)
        user = self.model(
            first_name=first_name,
            last_name=last_name,
            username=username,
            user_type=user_type,
            email=email,
            profile_pic=profile_pic,
        )
        user.set_password(password)
        user.save()
        return user


class CustomUser(AbstractUser):
    USER_CHOICES = (
        ("1", "Admin"),
        ("2", "Regd_Unit"),
        ("3", "District_Official"),
    )
    email = models.CharField(unique=True,max_length=30)
    user_type = models.CharField(choices=USER_CHOICES, max_length=50, default=1)
    phone_number = models.CharField(max_length=20, null=True)
    unit_name = models.ForeignKey(UnitName, on_delete=models.CASCADE, null=True)
    
    # The following Fields are only for conference officials
    clergy_district = models.ForeignKey(ClergyDistrict,
                                        on_delete=models.CASCADE,
                                        null=True)
    conference_member_count = models.IntegerField(null=True)
    conference_official_count = models.IntegerField(null=True)
    conference = models.ForeignKey('conference.Conference',
                                    on_delete=models.CASCADE,
                                    null=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    groups = models.ManyToManyField(
        'auth.Group',
        related_name='custom_users',
        blank=True,
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='custom_users',
        blank=True,
    )

    def __str__(self):
        return f"{self.username}"


class UnitRegistrationData(models.Model):
    registered_user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    status = models.CharField(max_length=100)


class UnitDetails(models.Model):
    registered_user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    registation_year = models.CharField(max_length=20)
    number_of_unit_members = models.IntegerField(null=True)

    def __str__(self):
        return (
            f"{self.registered_user.first_name}:{self.registered_user.unit_name.name}"
        )


class UnitMembers(models.Model):
    registered_user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    name = models.CharField(max_length=50)
    gender = models.CharField(max_length=50, null=True)
    dob = models.DateField(max_length=50)
    number = models.CharField(max_length=50)
    qualification = models.CharField(max_length=50, null=True)
    blood_group = models.CharField(max_length=50, null=True)

    def __str__(self):
        return f"{self.registered_user.unit_name.name} : {self.name}"


class UnitOfficials(models.Model):
    registered_user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)

    president_designation = models.CharField(max_length=20, null=True)
    president_name = models.CharField(max_length=50)
    president_phone = models.CharField(max_length=50)

    vice_president_name = models.CharField(max_length=50)
    vice_president_phone = models.CharField(max_length=50)

    secretary_name = models.CharField(max_length=50)
    secretary_phone = models.CharField(max_length=50)

    joint_secretary_name = models.CharField(max_length=50)
    joint_secretary_phone = models.CharField(max_length=50)

    treasurer_name = models.CharField(max_length=50)
    treasurer_phone = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.registered_user.unit_name.name}"


class UnitCouncilor(models.Model):
    registered_user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    unit_member = models.ForeignKey(UnitMembers, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.registered_user.unit_name.name} : {self.unit_member}"


# CONFERENCE MODELS

