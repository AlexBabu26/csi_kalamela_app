import random
import string
from django.core.management.base import BaseCommand
from auth_app.models import CustomUser


class Command(BaseCommand):
    help = "Reset passwords for all CustomUser accounts"

    def handle(self, *args, **kwargs):
        users = CustomUser.objects.filter(user_type=3)
        if not users.exists():
            self.stdout.write("No users found.")
            return
        
        self.stdout.write(f"Found {users.count()} users. Resetting passwords...")
        
        for user in users:            
            # Reset the user's password
            new_password = f"{user.clergy_district.name}{user.email[7:]}" 
            user.set_password(new_password)
            user.save()
            
            self.stdout.write(
                f"Password for {user.email} has been reset to: {new_password}"
            )
        
        self.stdout.write("Password reset complete.")
