from django.core.management.base import BaseCommand
from auth_app.models import UnitMembers
from kalamela.models import IndividualEventParticipation
from datetime import date

class Command(BaseCommand):
    help = 'Assigns unique chest numbers and categorizes participants as juniors or seniors based on DOB.'

    def handle(self, *args, **kwargs):
        # Define age ranges
        event_seniority_junior = (date(2004, 1, 12), date(2010, 6, 30))  # Junior age range
        event_seniority_senior = (date(1989, 7, 1), date(2004, 1, 11))  # Senior age range

        juniors_chest_number = 100
        seniors_chest_number = 401

        # Get all participants (UnitMembers)
        unit_members = UnitMembers.objects.all()

        # Iterate through each participant and assign chest number
        for member in unit_members:
            # Skip if the participant already has a chest number assigned
            if IndividualEventParticipation.objects.filter(participant=member, chest_number__isnull=False).exists():
                continue

            # Check if the participant falls in junior or senior category
            if event_seniority_junior[0] <= member.dob <= event_seniority_junior[1]:
                # Junior
                seniority_category = 'Junior'
                chest_number = juniors_chest_number
                juniors_chest_number += 1  # Increment chest number for the next junior
            elif event_seniority_senior[0] <= member.dob <= event_seniority_senior[1]:
                # Senior
                seniority_category = 'Senior'
                chest_number = seniors_chest_number
                seniors_chest_number += 1  # Increment chest number for the next senior
            else:
                # Skip if they don't match either category
                continue

            # Find the individual event participations for this participant
            individual_event_participations = IndividualEventParticipation.objects.filter(participant=member)

            # Assign the chest number and seniority category to all the participations of this participant
            for participation in individual_event_participations:
                participation.chest_number = chest_number
                participation.save()

                self.stdout.write(self.style.SUCCESS(
                    f"Assigned Chest Number {chest_number} to {participation.participant.name} ({participation.seniority_category})"
                ))
