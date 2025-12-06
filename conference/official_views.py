from django.shortcuts import (render,
                              redirect,
                              get_object_or_404)
from django.db.models import Q
from django.contrib import messages

from auth_app.models import (CustomUser,
                             ClergyDistrict,
                             UnitOfficials,
                             UnitCouncilor,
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


def view_conference(request):
    conference = Conference.objects.get(id=request.user.conference_id)
    max_count = request.user.conference_member_count
    member_ids = ConferenceDelegate.objects.filter(
        conference_id=request.user.conference_id,
        members__registered_user__unit_name__clergy_district_id = request.user.clergy_district_id
    ).exclude(members=None).values_list('members_id', flat=True)
    
    officials_ids = ConferenceDelegate.objects.filter(conference_id=request.user.conference_id,
                                                      officials__clergy_district__id=request.user.clergy_district.id).values_list('officials_id', flat=True)

    district = get_object_or_404(ClergyDistrict,
                                 id = request.user.clergy_district_id)
 
    unit_members = UnitMembers.objects.filter(
        registered_user__unit_name__clergy_district_id=district.id
    ).exclude(number=request.user.phone_number)
    
    rem_count = max_count-len(member_ids)
    
    allowed_count = request.user.conference_member_count
    member_count = len(member_ids)
    print("allowed count:", allowed_count)
    print("member count:", member_count)
    
    print(rem_count)
    
    context = {
        'conference':conference,
        'rem_count': rem_count,
        'max_count': max_count,
        'allowed_count':allowed_count,
        'member_count':member_count,
        'district': district.name,
        'unit_members': unit_members
    }
    
    return render(request,
                  "Conference/conference_user/conference_view.html",context)
    

def add_deligates(request, member_id):
     unit_member = UnitMembers.objects.get(id=member_id)
     max_count = request.user.conference_member_count
     conference_delegates = ConferenceDelegate.objects.filter(
                                                            conference_id=request.user.conference_id
                                                            ).filter(
                                                                Q(members__number=unit_member.number) | Q(officials__phone_number=unit_member.number)
                                            )
     
     member_ids = ConferenceDelegate.objects.filter(conference_id=request.user.conference_id,
                                                    members__registered_user__unit_name__clergy_district_id = request.user.clergy_district_id).exclude(members=None).values_list('members_id', flat=True)
     
     member_count = max_count-len(member_ids)
     print("member count:", member_count)
     
     if conference_delegates.exists():
        messages.warning(request,
                      "Member exists aleady !")
        return redirect('official_view_conference')
     else:
        conference_delegate = ConferenceDelegate.objects.create(
            conference = request.user.conference,
            officials = request.user,
            members = unit_member
        ) 
        print("member count:", member_count)
        if member_count == 0 :
            messages.success(request,
                            "Delegate has been added Successfully !")
            return redirect('view_delegates_official')
        
        else:
            messages.success(request,
                            "Delegate has been added Successfully !")
            return redirect('official_view_conference')

def view_delegates_official(request):
    member_ids = ConferenceDelegate.objects.filter(conference_id=request.user.conference_id,
                                                   members__registered_user__unit_name__clergy_district_id = request.user.clergy_district_id).exclude(members=None).values_list('members_id', flat=True)
    clergy_district_ids = request.user.clergy_district_id
    
    delegate_members = UnitMembers.objects.filter(id__in=member_ids)
    delegate_officials = CustomUser.objects.filter(clergy_district_id__in=[clergy_district_ids]).order_by('first_name')
        
    delegates_count = len(member_ids) + delegate_officials.count()
    
    print(delegates_count)
    
    max_count = request.user.conference_official_count + request.user.conference_member_count
    payment = ConferencePayment.objects.filter(
        conference_id=request.user.conference_id,
        uploaded_by__clergy_district_id=request.user.clergy_district_id
    ).first()
    
    amount_to_pay = max_count * 300
    
    context = {
        'delegate_members': delegate_members,
        'delegate_official':delegate_officials,
        'delegates_count': delegates_count,
        'max_count': max_count,
        'payment_status': payment.status if payment else None,
        'amount_to_pay':amount_to_pay
    }

    return render(request, 'Conference/conference_user/conference_delegates_official.html', context)

def remove_conference_member(request,member_id):
    member = get_object_or_404(ConferenceDelegate,members_id=member_id)
    member.delete()
    messages.success(request,f"{member.members.name} has been removed")
    return redirect('official_view_conference')

def official_make_conference_payment(request):
    conference_id = request.user.conference_id
    conference = get_object_or_404(Conference, id=conference_id)
    
    amount_to_pay = (request.user.conference_official_count + request.user.conference_member_count ) * 300
    print(amount_to_pay)

    if request.method == "POST":
        proof = request.FILES.get('proof')
        print(proof)
        
        if proof:
            ConferencePayment.objects.create(
                conference=conference,
                uploaded_by=request.user, 
                amount_to_pay=amount_to_pay,
                proof=proof,
                status='PAID'
            )
            
            messages.success(request, "Payment Data has been Uploaded!")
            # registration_status = ConferenceRegistrationData.objects.get(district_official=request.user)
            # registration_status.status = "Payment Verification"
            # registration_status.save() 
            
            return redirect('view_delegates_official')
        else:
            ConferencePayment.objects.create(
                conference=conference,
                uploaded_by=request.user,
                amount_to_pay=amount_to_pay,
                status='NOT PAID'
            )
            messages.success(request, "No Payment Proof has been received! Please upload the screenshot to verify the payment.")
            return redirect('view_delegates_official')


def confirm_payment(request):
    if method == request.POST:
        payment_id = request.POST.get("payment_id")
        proof = request.FILES.get("proof")
        
        payment_data = get_object_or_404(ConferencePayment,
                                        id=payment_id)
        
        payment_data.uploaded_by = request.user
        payment_data.proof = proof
        payment_data.status = 'PAID'
        payment_data.save()
        
        registration_status = ConferenceRegistrationData.objects.get(district_official=request.user)
        registration_status.status = "Payment Completed"
        
        messages.success(request,
                     "Payment Complted Successfully! ")
        return redirect('view_delegates_official')

def view_printout(request):
    pass

from collections import defaultdict
import openpyxl
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required

@login_required
def all_conference_info_official(request):
    # Get the logged-in user's conference ID
    user = request.user
    conference_id = user.conference.id if user.conference else None
    
    if not conference_id:
        return render(request, 'Conference/conference_admin/no_conference.html')  # Handle no conference case

    # Get delegates for the logged-in user's conference
    delegates = ConferenceDelegate.objects.filter(conference_id=conference_id).select_related('officials', 'members')
    
    district_info = defaultdict(lambda: {
        'officials': [],
        'members': [],
        'count_of_members': 0,
        'count_of_officials': 0,
    })

    for delegate in delegates:
        official = delegate.officials
        member = delegate.members
        
        # Get district name for the official
        district_name = official.clergy_district.name if official.clergy_district else 'Unknown District'
        
        # Check for unique officials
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

    if request.method == 'POST':
        # Create Excel workbook
        workbook = openpyxl.Workbook()
        worksheet = workbook.active
        worksheet.title = "Conference Data"

        # Add headers
        worksheet.append(["District", "Type", "Name", "Phone", "Count of Members", "Count of Officials"])

        # Only include data for the user's district
        for district, info in district_info.items():
            if district == user.clergy_district.name:  # Ensure we only write the user's district
                for official in info['officials']:
                    worksheet.append([district, "Official", official['name'], official['phone'], '', ''])
                for member in info['members']:
                    worksheet.append([district, "Member", member['name'], member['phone'], '', ''])
                worksheet.append([district, "Counts", '', '', info['count_of_members'], info['count_of_officials']])
        
        # Create a response to send the Excel file
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename="conference_data_{conference_id}.xlsx"'
        workbook.save(response)
        return response
    return redirect('view_delegates_official')  
