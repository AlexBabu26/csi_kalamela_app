from django.shortcuts import (render,
                              redirect,
                              get_object_or_404)
from django.db.models import Q
from django.contrib import messages

from auth_app.models import (CustomUser,
                             ClergyDistrict,
                             UnitName,
                             UnitMembers)

from auth_app.forms import (CustomUserForm,
                            )

from conference.forms import (ConferenceForm)

from conference.models import (
    ConferenceRegistrationData,
    Conference,
    ConferenceDelegate,
    ConferencePayment
)


def create_conference(request):
    if request.method == "POST":
        conference_from = ConferenceForm(request.POST)
        if conference_from.is_valid():

            conference_data = conference_from.save(commit=False)
            conference_data.status = 'Active'
            conference_data.save()

            messages.success(request, "Conference Data has been added !")

            return redirect('conference_home_page')
        return redirect('conference_home_page')



def update_conference(request, conference_id):
    conference = get_object_or_404(Conference, id=conference_id)

    if request.method == "POST":
        title = request.POST.get('title')
        details = request.POST.get('details')

        conference.title = title
        conference.details = details
        conference.save()

        messages.success(request, "Conference data has been updated!")
        return redirect('conference_home_page')

    context = {
        'conference': conference
    }
    return render(request,
                  'Conference/conference_admin/update_conference_admin.html',
                  context)



def delete_conference(request, conference_id):
    conference = get_object_or_404(Conference, id=conference_id)
    conference.delete()
    messages.success(request, "Conference data has been updated!")
    return redirect('conference_home_page')



from collections import defaultdict
import openpyxl
from openpyxl.styles import Alignment
from django.http import HttpResponse
def all_conference_info(request, conference_id):
    delegates = ConferenceDelegate.objects.filter(conference_id=conference_id).select_related('officials', 'members')

    delegate_member_names = delegates.values_list('members__name',flat=True)
    delegate_official_names = delegates.values_list('officials__first_name',flat=True)


    district_info = defaultdict(lambda: {
        'officials': [],  # List to hold official objects
        'members': [],    # List to hold member objects
        'count_of_members': 0,
        'count_of_officials': 0,
        'count_of_male_members': 0,
        'count_of_female_members': 0,
        'count_of_male_officials': 0,
        'count_of_female_officials': 0,
        'count_of_total_male': 0,
        'count_of_total_female': 0,
        'total_count':0,
        'seen_officials': set()  # Set to track unique officials
    })

    for delegate in delegates:
        official = delegate.officials
        member = delegate.members

        district_name = official.clergy_district.name if official.clergy_district else 'Unknown District'


        # Check if the official has already been added to the list
        if official.id not in district_info[district_name]['seen_officials']:
            unit_id = UnitMembers.objects.get(name=official.first_name).registered_user.unit_name.id
            unit_name = UnitName.objects.get(id=unit_id).name
            district_info[district_name]['officials'].append({
                'name': official.first_name,
                'phone': official.phone_number,
                'id': official.id,
                'unit':unit_name
            })
            district_info[district_name]['seen_officials'].add(official.id)  # Mark this official as seen

            if UnitMembers.objects.filter(name = official.first_name,gender='M').first():
                district_info[district_name]['count_of_male_officials'] += 1

            if UnitMembers.objects.filter(name = official.first_name,gender='F').first():
                district_info[district_name]['count_of_female_officials'] += 1

        # Add member details if available
        if member:
            unit_id = UnitMembers.objects.filter(name=member.name).first().registered_user.unit_name.id
            unit_name = UnitName.objects.get(id=unit_id).name
            district_info[district_name]['members'].append({
                'name': member.name,
                'phone': member.number,
                'id': member.id,
                'unit':unit_name,
            })
            district_info[district_name]['count_of_members'] += 1

            if member.gender == 'M':
                district_info[district_name]['count_of_male_members'] += 1

            if member.gender == 'F':
                district_info[district_name]['count_of_female_members'] += 1

        # Update counts for officials
        district_info[district_name]['count_of_total_male'] = district_info[district_name]['count_of_male_officials'] + district_info[district_name]['count_of_male_members']
        district_info[district_name]['count_of_total_female'] = district_info[district_name]['count_of_female_officials'] + district_info[district_name]['count_of_female_members']
        district_info[district_name]['total_count'] = district_info[district_name]['count_of_total_male'] + district_info[district_name]['count_of_total_female']

    # excel worknbook code begins here:
    if request.method == 'POST':
        # Create Excel workbook
        workbook = openpyxl.Workbook()
        worksheet = workbook.active
        worksheet.title = "Conference Data"

        # Add headers
        worksheet.append(["District", "Type", "Details", "Count",])

        # Populate the worksheet with data
        for district, info in district_info.items():
            # Add officials
            for official in info['officials']:
                worksheet.append([district, "Official", 
                                  official['name']+"\n"+official['phone']+"\n"+official['unit'],
                                  '',])

            # Add members
            for member in info['members']:
                worksheet.append([district, "Official", 
                                  member['name']+"\n"+member['phone']+"\n"+member['unit'],
                                  '',])

            # Add counts row at the end of the district's data
            worksheet.append([
                                district, 
                                "Counts", 
                                '', 
                                "Male(s): " + str(info['count_of_total_male']) + "\n" + 
                                "Female(s): " + str(info['count_of_total_female']) + "\n" + 
                                "Total: " + str(info['total_count'])
                            ])

        for cell in worksheet['C']:  # Assuming 'C' is the third column
            cell.alignment = Alignment(wrap_text=True)
            
        for cell in worksheet['D']:  # Assuming 'D' is the third column
            cell.alignment = Alignment(wrap_text=True)
        
        # Create a response to send the Excel file
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename="conference_data_{conference_id}.xlsx"'
        workbook.save(response)
        return response
    # excel workbook code ends here
    context = {
        'district_info': dict(district_info),
        'conference_id': conference_id
    }

    return render(request, 'Conference/conference_admin/conference_admin_all_info.html', context)



def view_all_members(request,conference_id,district_id ):
    conference = get_object_or_404(Conference, id=conference_id)
    members = UnitMembers.objects.filter(registered_user__unit_name__clergy_district__id=district_id).order_by('name')
    context = {
        'members':members,
        'conference_id': conference.id
    }
    return render(request,
                  "Conference/conference_admin/conference_admin_all_members.html",
                  context)


def add_delegate_officials(request):
    if request.method == "POST":
        conference_id = request.POST.get("conference_id")
        conference = get_object_or_404(Conference, id=conference_id)
        member_id = request.POST.get("member_id")

        member_obj = get_object_or_404(UnitMembers, id=member_id)
        member_district_id = member_obj.registered_user.unit_name.clergy_district.id
        district = get_object_or_404(ClergyDistrict, id=member_district_id)

        conference_delegates = ConferenceDelegate.objects.filter(
            conference_id=conference_id,
            officials__clergy_district__id=member_district_id
        )

        print("delegates_count:", conference_delegates.count())

        cleaned_name = member_obj.name.replace(" ", "")
        password = cleaned_name + member_obj.number[:2]

        under_30_list = ['ADOOR', 'KOTTAYAM', 'KUMPALAMPOIKA', 'MALLAPPALLY', 'MAVELIKKARA', 'PALLOM', 'THIRUVALLA']
        under_25_list = ['ELANTHOOR', 'EATTUMANOOR', 'KODUKULANJI', 'MUNDAKKAYAM', 'PUNNAVELY']

        max_conference_member_count = 0
        if district.name in under_30_list:
            max_conference_member_count = 25
        elif district.name in under_25_list:
            max_conference_member_count = 20

        # Create the official user
        official_user = CustomUser(
            username=member_obj.number,
            email=member_obj.number,
            first_name=member_obj.name,
            phone_number=member_obj.number,
            conference_id=conference_id,
            clergy_district_id=member_district_id,
            conference_official_count=5,
            conference_member_count=max_conference_member_count,
            user_type=3
        )

        official_user.set_password(password)
        official_user.save()

        conference_reg = ConferenceRegistrationData(
            district_official=official_user,
            status="Registration Started"
        )
        conference_reg.save()

        ConferenceDelegate.objects.create(
            conference=conference,
            officials=official_user
        )

        messages.success(request, "Delegate official account added successfully!")
        return redirect("add_conference_official")



def view_district_official(request):
    members = UnitMembers.objects.all()
    conferences = Conference.objects.filter(status='Active')
    district_officials = CustomUser.objects.filter(user_type=3)

    context = {
        "conferences": conferences,
        'district_officials': district_officials,
        'members':members
    }
    return render(request,
                  "Conference/conference_admin/conference_admin_officials.html",
                  context)


def update_district_official(request, user_id):
    district_official = get_object_or_404(CustomUser, id=user_id)

    if request.method == 'POST':
        form = CustomUserForm(request.POST, instance=district_official)
        if form.is_valid():
            user_instance = form.save()

            # Retrieve counts and district ID from the saved instance
            officials_count = user_instance.conference_official_count
            members_count = user_instance.conference_member_count
            user_district_id = user_instance.clergy_district.id

            # Fetch all district users' IDs in one query
            all_district_users_id = list(
                CustomUser.objects.filter(clergy_district_id=user_district_id).values_list('id', flat=True)
            )

            if all_district_users_id:
                # Fetch users and update counts
                custom_users = CustomUser.objects.filter(id__in=all_district_users_id)
                for user in custom_users:
                    user.conference_official_count = officials_count
                    user.conference_member_count = members_count

                # Bulk update all modified users
                CustomUser.objects.bulk_update(custom_users, ['conference_official_count', 'conference_member_count'])

            print("User district:", user_district_id)
            messages.success(request, "District Officials updated successfully!")
            return redirect('add_conference_official')

    else:
        form = CustomUserForm(instance=district_official)

    context = {
        'form': form,
        'district_official': district_official
    }
    return render(request,
                  'Conference/conference_admin/update_official_admin.html',
                  context)


def delete_district_official(request, user_id):
    district_official = get_object_or_404(CustomUser, id=user_id)
    district_official.delete()
    messages.success(request, "District data has been Removed!")
    return redirect('add_conference_official')

import openpyxl
from django.http import HttpResponse
def admin_payment_info(request,conference_id):
    conference_id = conference_id

    if not conference_id:
            return render(request, 'Conference/conference_admin/no_conference.html')

        # Fetch delegates for the logged-in user's conference
    delegates = ConferenceDelegate.objects.filter(conference_id=conference_id).select_related('officials', 'members')

    district_info = defaultdict(lambda: {
        'officials': [],
        'members': [],
        'payments': [],  # List to hold payment objects
        'count_of_members': 0,
        'count_of_officials': 0,
    })

    for delegate in delegates:
        official = delegate.officials
        member = delegate.members

        delegates = ConferenceDelegate.objects.filter(conference_id=conference_id).select_related('officials', 'members')

    district_info = defaultdict(lambda: {
        'officials': [],
        'members': [],
        'payments': [],  # List to hold payment objects
        'count_of_members': 0,
        'count_of_officials': 0,
    })

    for delegate in delegates:
        official = delegate.officials
        member = delegate.members

        delegates = ConferenceDelegate.objects.filter(conference_id=conference_id).select_related('officials', 'members')

    district_info = defaultdict(lambda: {
        'officials': [],
        'members': [],
        'payments': [],  # List to hold payment objects
        'count_of_members': 0,
        'count_of_officials': 0,
    })

    for delegate in delegates:
        official = delegate.officials
        member = delegate.members

        district_name = official.clergy_district.name if official.clergy_district else 'Unknown District'

        # Add unique official
        if official.id not in [o['id'] for o in district_info[district_name]['officials']]:
            district_info[district_name]['officials'].append({
                'name': official.first_name,
                'phone': official.phone_number,
                'id': official.id,
            })
            district_info[district_name]['count_of_officials'] += 1

        # Add member details if available
        if member:
            district_info[district_name]['members'].append({
                'name': member.name,
                'phone': member.number,
                'id': member.id,
            })
            district_info[district_name]['count_of_members'] += 1

        # Fetch payment details for the conference and associated official
        payments = ConferencePayment.objects.filter(conference_id=conference_id, uploaded_by=official).distinct()

        # Create a set to track unique payment details
        unique_payments = {}

        for payment in payments:
            payment_key = (payment.amount_to_pay, payment.uploaded_by.id, payment.date, payment.status)
            if payment_key not in unique_payments:
                unique_payments[payment_key] = {
                    'amount_to_pay': payment.amount_to_pay,
                    'uploaded_by': payment.uploaded_by.first_name,
                    'date': payment.date.replace(tzinfo=None) if payment.date else None,
                    'status': payment.status,
                    'proof': payment.proof.url if payment.proof else None,
                }

        # Add unique payment details to the district's payment list
        district_info[district_name]['payments'].extend(unique_payments.values())

    # Consolidate payments to avoid redundancy
    for district, info in district_info.items():
        seen_payments = set()
        consolidated_payments = []
        for payment in info['payments']:
            payment_identifier = (payment['amount_to_pay'], payment['uploaded_by'])
            if payment_identifier not in seen_payments:
                consolidated_payments.append(payment)
                seen_payments.add(payment_identifier)
        district_info[district]['payments'] = consolidated_payments


    if request.method == 'POST':
        workbook = openpyxl.Workbook()
        worksheet = workbook.active
        worksheet.title = "Conference Data"

        worksheet.append(["District", "Type", "Name", "Phone", "Count of Members", "Count of Officials"])

        for district, info in district_info.items():
            for official in info['officials']:
                worksheet.append([district, "Official", official['name'], official['phone'], '', ''])

            for member in info['members']:
                worksheet.append([district, "Member", member['name'], member['phone'], '', ''])

            worksheet.append([district, "Counts", '', '', info['count_of_members'], info['count_of_officials']])

            for payment in info['payments']:
                worksheet.append([district,
                                  "Payment",
                                  payment['amount_to_pay'],
                                  payment['uploaded_by'],
                                  payment['date'].strftime("%Y-%m-%d %H:%M:%S") if payment['date'] else '',  # Format the date
                                  payment['status']])

        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename="conference_data_{conference_id}.xlsx"'
        workbook.save(response)
        return response


    context = {
        'district_info': dict(district_info),
        'conference_id': conference_id
    }

    return render(request, 'Conference/conference_admin/admin_payment_info.html', context)
