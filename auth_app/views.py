from django.shortcuts import render, redirect, HttpResponse
from django.contrib.auth import authenticate, logout, login, get_user_model
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q


import openpyxl
from openpyxl.styles import Font
from django.http import HttpResponse


from .models import *
from .forms import CustomUserForm

from datetime import date


user_id = ""

# commenting the following common landing to re-route the login to kalamela lading. will uncomment when merging the apps. 
# def landing(request):
#     return render(request, "Conference/conference_login.html")


def base(request):
    return render(request, "base.html")


def login_page(request):
    return render(request, "login.html")


def forgot_password(request):
    if request.method == "POST":
        password = request.POST.get("pass2")
        email = request.POST.get("mail2")
        user_model = get_user_model()
        user = user_model.objects.get(email=email)
        user.set_password(password)
        user.save()
        # Redirect to a success page or URL
        messages.error(request, "Password Reset Successfull !")
        return redirect("login_page")
    return render(request, "login.html")


def do_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        try:
            user = CustomUser.objects.get(
                Q(username=username) | Q(phone_number=username)
            )
            print(user)
            print("first try block:", user)

            unit_registration_data = UnitRegistrationData.objects.filter(
                registered_user=user
            ).first()

            if user.check_password(password):
                print("password check - true")
                # user=authenticate(request,username=username,password=password)
                print("authentication begins", user)
                if user is not None:
                    print("user found")
                    try:
                        if user.user_type == "1":
                            login(request, user)
                            return redirect("admin_home_conference")
                        elif user.user_type == "2":
                            login(request, user)
                            print("Redg. user login...")

                            if (
                                unit_registration_data.status
                                == "Registration Completed"
                            ):
                                return redirect("finish_registration")
                            else:
                                return redirect("application_form")

                        else:
                            messages.error(
                                request, "Invalid User Credentials (No user found)"
                            )
                        return redirect("login_page")
                    except:
                        pass
            else:
                messages.error(request, "Invalid Password")
                return redirect("login_page")
        except CustomUser.DoesNotExist:
            messages.error(request, "No User Found")
            return redirect("login_page")
    return render(request, "login.html")


def do_logout(request):
    logout(request)
    return redirect("landing")


def add_registered_user(request):

    clergy_districts = ClergyDistrict.objects.all()
    custom_user_form = CustomUserForm()

    context = {
        "clergy_districts": clergy_districts,
        "custom_user_form": custom_user_form,
    }

    if request.method == "POST":

        dist_id = request.POST.get("dist_id")
        unit_name_id = request.POST.get("unit_name")
        re_phone_number = request.POST.get("phone2")

        dist_name = ClergyDistrict.objects.get(id=dist_id)
        unit_name = UnitName.objects.get(id=unit_name_id)

        form_data = CustomUserForm(request.POST)

        if form_data.is_valid():
            phone_number = form_data.cleaned_data["phone_number"]
            password = form_data.cleaned_data["password"]

            if phone_number != re_phone_number:
                messages.warning(request, "The Given Phone Numbers Does not Match!")
                return redirect("add_registered_user")

            if CustomUser.objects.filter(phone_number=phone_number).exists():
                messages.warning(request, "Phone Number is already taken")
                return redirect("add_registered_user")

            if CustomUser.objects.filter(unit_name__id=unit_name_id).exists():
                messages.warning(request, "Unit has been registered already")
                return redirect("add_registered_user")

            else:
                form_data.username = "username"
                custom_user = form_data.save()

                district_code = dist_name.name[:3]

                print(district_code)

                registration_number = f"MKDYM/{district_code}/00{custom_user.id}"

                custom_user.email = registration_number
                custom_user.username = registration_number
                custom_user.user_type = 2
                custom_user.unit_name = unit_name
                custom_user.set_password(password)
                custom_user.save()

                unit_reg = UnitRegistrationData(
                    registered_user=custom_user, status="Registration Started"
                )

                unit_reg.save()

                request.session["registration_number"] = registration_number

                messages.success(
                    request,
                    "User Registration Has been Successfull with <br> User ID: MKDYM/{unit_name.name}/{custom_user.id}",
                )
                return redirect("registration_success")

    return render(request, "add_registered_user.html", context)
    # return render(request,'registration_success.html',context)


def registration_success(request):
    registration_number = request.session.get("registration_number", None)
    print(registration_number)
    if registration_number is None:
        print("No Registration ID foound inside the function")

    context = {"registration_number": registration_number}

    # del request.session['registration_number']

    return render(request, "registration_success.html", context)


from django.http import JsonResponse


def get_unit_names(request):
    district_id = request.GET.get("district_id")
    print("District ID", district_id)
    unit_names = UnitName.objects.filter(clergy_district_id=district_id)
    data = [{"id": unit.id, "name": unit.name} for unit in unit_names]
    return JsonResponse(data, safe=False)


# Custom Admin Module Functions Begins Here;


# Export Data - Export Modules
def admin_export_data(request):
    district_list = ClergyDistrict.objects.all()
    unit_list = UnitName.objects.all()

    context = {
        "district_list": district_list,
        "unit_list": unit_list,
    }

    return render(request, "Admin/admin_export_data.html", context)


def admin_export_districtwise_officials_data(request):

    if request.method == "POST":
        district_id = request.POST.get("district_id")
        print(district_id)
        district_data = ClergyDistrict.objects.get(id=district_id)

        unit_officials = UnitOfficials.objects.filter(
            registered_user__unit_name__clergy_district__id=district_id
        )

        # Create a workbook and select the active worksheet
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = f"Unit Officials - {district_data.name}"

        # Define the headers
        headers = [
            "Unit Name",
            "President Name",
            "President Phone",
            "Vice President Name",
            "Vice President Phone",
            "Secretary Name",
            "Secretary Phone",
            "Joint Secretary Name",
            "Joint Secretary Phone",
            "Treasurer Name",
            "Treasurer Phone",
        ]
        ws.append(headers)

        # Apply a bold font to the headers
        header_font = Font(bold=True)
        for cell in ws["1:1"]:
            cell.font = header_font

        # Add data rows
        for official in unit_officials:
            row = [
                official.registered_user.unit_name.name,
                official.president_name,
                official.president_phone,
                official.vice_president_name,
                official.vice_president_phone,
                official.secretary_name,
                official.secretary_phone,
                official.joint_secretary_name,
                official.joint_secretary_phone,
                official.treasurer_name,
                official.treasurer_phone,
            ]
            ws.append(row)

        # Adjust column width to fit the content
        for column in ws.columns:
            max_length = 0
            column = list(column)
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(cell.value)
                except:
                    pass
            adjusted_width = max_length + 2
            ws.column_dimensions[column[0].column_letter].width = adjusted_width

        # Set the response to download the Excel file
        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        response["Content-Disposition"] = (
            f"attachment; filename={district_data.name}_unit_officials.xlsx"
        )

        wb.save(response)

        return response
    return redirect("admin_export_data")


def admin_export_unitwise_officials_data(request):
    if request.method == "POST":
        unit_id = request.POST.get("unit_id")

        unit_officials = UnitOfficials.objects.filter(
            registered_user__unit_name__id=unit_id
        ).first()

        unit_data = UnitName.objects.get(id=unit_id)

        # Create a workbook and select the active worksheet
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = f"Unit Officials - {unit_data.name}"

        # Define the headers
        headers = [
            "Unit Name",
            "President Name",
            "President Phone",
            "Vice President Name",
            "Vice President Phone",
            "Secretary Name",
            "Secretary Phone",
            "Joint Secretary Name",
            "Joint Secretary Phone",
            "Treasurer Name",
            "Treasurer Phone",
        ]
        ws.append(headers)

        # Apply a bold font to the headers
        header_font = Font(bold=True)
        for cell in ws["1:1"]:
            cell.font = header_font

        # Add data rows
        row = [
            unit_officials.registered_user.unit_name.name,
            unit_officials.president_name,
            unit_officials.president_phone,
            unit_officials.vice_president_name,
            unit_officials.vice_president_phone,
            unit_officials.secretary_name,
            unit_officials.secretary_phone,
            unit_officials.joint_secretary_name,
            unit_officials.joint_secretary_phone,
            unit_officials.treasurer_name,
            unit_officials.treasurer_phone,
        ]
        ws.append(row)

        # Adjust column width to fit the content
        for column in ws.columns:
            max_length = 0
            column = list(column)
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(cell.value)
                except:
                    pass
            adjusted_width = max_length + 2
            ws.column_dimensions[column[0].column_letter].width = adjusted_width

        # Set the response to download the Excel file
        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        response["Content-Disposition"] = (
            f"attachment; filename={unit_data.name}_unit_officials.xlsx"
        )

        wb.save(response)

        return response
    return redirect("admin_export_data")


def admin_export_districtwise_councilors_data(request):
    if request.method == "POST":
        district_id = request.POST.get("district_id")
        district_data = ClergyDistrict.objects.get(id=district_id)

        unit_councilors = UnitCouncilor.objects.filter(
            registered_user__unit_name__clergy_district__id=district_id
        ).order_by("registered_user__unit_name__name")

        # Create a workbook and select the active worksheet
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = f"Unit Councilors - {district_data.name}"

        # Define the headers
        headers = ["Name", "Contact", "Unit Name"]
        ws.append(headers)

        # Apply a bold font to the headers
        header_font = Font(bold=True)
        for cell in ws["1:1"]:
            cell.font = header_font

        # Add data rows
        for member in unit_councilors:
            row = [
                member.unit_member.name,
                f"+91 {member.unit_member.number}",
                member.registered_user.unit_name.name,
            ]
            ws.append(row)

        # Adjust column width to fit the content
        for column in ws.columns:
            max_length = 0
            column = list(column)
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(cell.value)
                except:
                    pass
            adjusted_width = max_length + 2
            ws.column_dimensions[column[0].column_letter].width = adjusted_width

        # Set the response to download the Excel file
        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        response["Content-Disposition"] = (
            f"attachment; filename={district_data.name}_unit_councilors.xlsx"
        )

        wb.save(response)

        return response

    return redirect("admin_export_data")


def admin_export_unitwise_councilors_data(request):
    if request.method == "POST":
        unit_id = request.POST.get("unit_id")

        unit_officials = UnitOfficials.objects.filter(
            registered_user__unit_name__id=unit_id
        ).first()

        unit_data = UnitName.objects.get(id=unit_id)

        unit_councilors = UnitCouncilor.objects.filter(
            registered_user__unit_name__id=unit_id
        ).order_by("registered_user__unit_name__name")

    # Create a workbook and select the active worksheet
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f"Unit Councilors-{unit_data.name}"

    # Define the headers
    headers = ["Name", "Contact", "Unit Name"]
    ws.append(headers)

    # Apply a bold font to the headers
    header_font = Font(bold=True)
    for cell in ws["1:1"]:
        cell.font = header_font

    # Add data rows
    for member in unit_councilors:
        row = [
            member.unit_member.name,
            f"+91 {member.unit_member.number}",
            member.registered_user.unit_name.name,
        ]
        ws.append(row)

    # Adjust column width to fit the content
    for column in ws.columns:
        max_length = 0
        column = list(column)
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(cell.value)
            except:
                pass
        adjusted_width = max_length + 2
        ws.column_dimensions[column[0].column_letter].width = adjusted_width

    # Set the response to download the Excel file
    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = (
        f"attachment; filename={unit_data.name}_unit_councilors.xlsx"
    )

    wb.save(response)

    return response

    return redirect("admin_export_data")


def admin_export_districtwise_members_data(request):
    pass


def admin_export_unitwise_members_data(request):
    pass


# export module ends


from django.db.models import Subquery, Count


def admin_home_page(request):
    try:
        districts = ClergyDistrict.objects.all()
        units = UnitName.objects.all()
        units_data = UnitRegistrationData.objects.exclude(
            registered_user=request.user
        ).order_by("registered_user__unit_name__clergy_district__name")
        unit_members_count = UnitMembers.objects.all().count()
        unit_members_males_count = UnitMembers.objects.filter(gender="M").count()
        unit_females_count = UnitMembers.objects.filter(gender="F").count()

        # Annotate unit_members_data with member counts per unit
        unit_members_data = (
            UnitMembers.objects.values("registered_user__unit_name__name")
            .annotate(count=Count("id"))
            .order_by("-count")
        )

        # Get the unit with the maximum number of members
        max_member_unit = unit_members_data.first()


        dist_list = [district.name for district in districts]
        units_list = [unit.name for unit in units]

        regd_districts = (
            UnitRegistrationData.objects.filter(
                registered_user__unit_name__clergy_district__name__in=dist_list
            )
            .values("registered_user__unit_name__clergy_district__name")
            .distinct()
        )
        regd_units = (
            UnitRegistrationData.objects.filter(
                registered_user__unit_name__name__in=units_list
            )
            .values("registered_user__unit_name__name")
            .distinct()
        )

        un_regd_dists = ClergyDistrict.objects.exclude(name__in=dist_list)
        un_regd_units = UnitName.objects.exclude(name__in=units_list)

        un_regd_districts = ClergyDistrict.objects.exclude(
            name__in=Subquery(regd_districts)
        )
        un_regd_units = UnitName.objects.exclude(name__in=Subquery(regd_units))

        un_regd_districts_list = [unreg_dist.name for unreg_dist in un_regd_districts]
        un_regd_units_list = [unreg_unit.name for unreg_unit in un_regd_units]

        completed_dists_precent = "{:.2f}".format(
            (regd_districts.count() / len(dist_list)) * 100
        )
        completed_units_precent = "{:.2f}".format(
            (regd_units.count() / len(units_list)) * 100
        )

        context = {
            "units_data": units_data,
            "total_dist_count": len(dist_list),
            "total_units_count": len(units_list),
            "completed_dist_count": regd_districts.count(),
            "completed_units_count": regd_units.count(),
            "completed_dists_percent": completed_dists_precent,
            "completed_units_percent": completed_dists_precent,
            "un_regd_dists": un_regd_districts_list,
            "un_regd_units": un_regd_units_list,
            "total_unit_members": unit_members_count,
            "total_male_members": unit_members_males_count,
            "total_female_members": unit_females_count,
            "max_member_unit": f"{max_member_unit['registered_user__unit_name__name']}",
            "max_member_unit_count": f"{max_member_unit['count']}",
        }

        return render(request, "Admin/admin_home_page.html", context)

    except Exception:
        return render(request, "Admin/admin_home_page.html")

def admin_home_conference(request):
    try:
        districts = ClergyDistrict.objects.all()
        units = UnitName.objects.all()
        units_data = UnitRegistrationData.objects.exclude(
            registered_user=request.user
        ).order_by("registered_user__unit_name__clergy_district__name")
        unit_members_count = UnitMembers.objects.all().count()
        unit_members_males_count = UnitMembers.objects.filter(gender="M").count()
        unit_females_count = UnitMembers.objects.filter(gender="F").count()

        # Annotate unit_members_data with member counts per unit
        unit_members_data = (
            UnitMembers.objects.values("registered_user__unit_name__name")
            .annotate(count=Count("id"))
            .order_by("-count")
        )

        # Get the unit with the maximum number of members
        max_member_unit = unit_members_data.first()


        dist_list = [district.name for district in districts]
        units_list = [unit.name for unit in units]

        regd_districts = (
            UnitRegistrationData.objects.filter(
                registered_user__unit_name__clergy_district__name__in=dist_list
            )
            .values("registered_user__unit_name__clergy_district__name")
            .distinct()
        )
        regd_units = (
            UnitRegistrationData.objects.filter(
                registered_user__unit_name__name__in=units_list
            )
            .values("registered_user__unit_name__name")
            .distinct()
        )

        un_regd_dists = ClergyDistrict.objects.exclude(name__in=dist_list)
        un_regd_units = UnitName.objects.exclude(name__in=units_list)

        un_regd_districts = ClergyDistrict.objects.exclude(
            name__in=Subquery(regd_districts)
        )
        un_regd_units = UnitName.objects.exclude(name__in=Subquery(regd_units))

        un_regd_districts_list = [unreg_dist.name for unreg_dist in un_regd_districts]
        un_regd_units_list = [unreg_unit.name for unreg_unit in un_regd_units]

        completed_dists_precent = "{:.2f}".format(
            (regd_districts.count() / len(dist_list)) * 100
        )
        completed_units_precent = "{:.2f}".format(
            (regd_units.count() / len(units_list)) * 100
        )

        context = {
            "units_data": units_data,
            "total_dist_count": len(dist_list),
            "total_units_count": len(units_list),
            "completed_dist_count": regd_districts.count(),
            "completed_units_count": regd_units.count(),
            "completed_dists_percent": completed_dists_precent,
            "completed_units_percent": completed_dists_precent,
            "un_regd_dists": un_regd_districts_list,
            "un_regd_units": un_regd_units_list,
            "total_unit_members": unit_members_count,
            "total_male_members": unit_members_males_count,
            "total_female_members": unit_females_count,
            "max_member_unit": f"{max_member_unit['registered_user__unit_name__name']}",
            "max_member_unit_count": f"{max_member_unit['count']}",
        }

        return render(request, "Admin/admin_home_conference.html", context)

    except Exception:
        return render(request, "Admin/admin_home_conference.html")


def admin_view_individual_units(request, id):
    units_data = CustomUser.objects.filter(id=id).first()
    unit_officials = UnitOfficials.objects.filter(registered_user__id=id).first()
    unit_councilors = UnitCouncilor.objects.filter(registered_user__id=id)
    unit_members = UnitMembers.objects.filter(registered_user__id=id)

    unit_members_data = {}

    for i in unit_members:
        dob = i.dob
        today = date.today()
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        unit_members_data.update({i: age})

    context = {
        "units_data": units_data,
        "unit_officials": unit_officials,
        "unit_councilors": unit_councilors,
        "unit_members_count": unit_members.count(),
        "unit_members_data": unit_members_data,
    }

    return render(request, "Admin/admin_view_individual_units.html", context)


def admin_all_officials(request):
    unit_officials = UnitOfficials.objects.exclude(registered_user__id=request.user.id)

    context = {
        "unit_officials": unit_officials,
    }

    return render(request, "Admin/admin_all_officials.html", context)


def officials_export_to_excel(request):
    unit_officials = UnitOfficials.objects.exclude(
        registered_user__id=request.user.id
    ).order_by("registered_user__unit_name__name")

    # Create a workbook and select the active worksheet
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Unit Officials"

    # Define the headers
    headers = [
        "Unit Name",
        "President Name",
        "President Phone",
        "Vice President Name",
        "Vice President Phone",
        "Secretary Name",
        "Secretary Phone",
        "Joint Secretary Name",
        "Joint Secretary Phone",
        "Treasurer Name",
        "Treasurer Phone",
    ]
    ws.append(headers)

    # Apply a bold font to the headers
    header_font = Font(bold=True)
    for cell in ws["1:1"]:
        cell.font = header_font

    # Add data rows
    for official in unit_officials:
        row = [
            official.registered_user.unit_name.name,
            official.president_name,
            official.president_phone,
            official.vice_president_name,
            official.vice_president_phone,
            official.secretary_name,
            official.secretary_phone,
            official.joint_secretary_name,
            official.joint_secretary_phone,
            official.treasurer_name,
            official.treasurer_phone,
        ]
        ws.append(row)

    # Adjust column width to fit the content
    for column in ws.columns:
        max_length = 0
        column = list(column)
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(cell.value)
            except:
                pass
        adjusted_width = max_length + 2
        ws.column_dimensions[column[0].column_letter].width = adjusted_width

    # Set the response to download the Excel file
    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = "attachment; filename=unit_officials.xlsx"

    wb.save(response)

    return response


def admin_all_councilors(request):
    unit_councilors = UnitCouncilor.objects.exclude(registered_user__id=request.user.id)

    context = {"unit_councilors": unit_councilors}

    return render(request, "Admin/admin_all_councilors.html", context)


def councilors_export_to_excel(request):
    unit_councilors = UnitCouncilor.objects.exclude(
        registered_user__id=request.user.id
    ).order_by("registered_user__unit_name__name")

    # Create a workbook and select the active worksheet
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Unit Councilors"

    # Define the headers
    headers = ["Name", "Contact", "Unit Name"]
    ws.append(headers)

    # Apply a bold font to the headers
    header_font = Font(bold=True)
    for cell in ws["1:1"]:
        cell.font = header_font

    # Add data rows
    for member in unit_councilors:
        row = [
            member.unit_member.name,
            f"+91 {member.unit_member.number}",
            member.registered_user.unit_name.name,
        ]
        ws.append(row)

    # Adjust column width to fit the content
    for column in ws.columns:
        max_length = 0
        column = list(column)
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(cell.value)
            except:
                pass
        adjusted_width = max_length + 2
        ws.column_dimensions[column[0].column_letter].width = adjusted_width

    # Set the response to download the Excel file
    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = "attachment; filename=unit_councilors.xlsx"

    wb.save(response)

    return response


def admin_all_members(request):

    unit_members = UnitMembers.objects.exclude(
        registered_user__id=request.user.id
    ).order_by("registered_user__unit_name__name")
    unit_members_count = unit_members.count()

    unit_members_data = {}
    unit_name = ""

    for i in unit_members:
        dob = i.dob
        today = date.today()
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        unit_members_data.update({i: age})

    context = {
        "unit_members_data": unit_members_data,
        "unit_members_count": unit_members_count,
    }
    return render(request, "Admin/admin_all_members.html", context)


def member_export_to_excel(request):
    unit_members = UnitMembers.objects.all()

    unit_members_data = {}
    unit_name = ""

    for i in unit_members:
        dob = i.dob
        today = date.today()
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        unit_members_data.update({i: age})

    # Create a workbook and select the active worksheet
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Unit Members"

    # Define the headers
    headers = [
        "Name",
        "Contact",
        "Age",
        "DoB",
        "Qualification",
        "Blood Group",
        "Unit Name",
    ]
    ws.append(headers)

    # Apply a bold font to the headers
    header_font = Font(bold=True)
    for cell in ws["1:1"]:
        cell.font = header_font

    # Add data rows
    for member, age in unit_members_data.items():
        row = [
            member.name,
            f"+91 {member.number}",
            age,
            member.dob,
            member.qualification,
            member.blood_group,
            member.registered_user.unit_name.name,
        ]
        ws.append(row)

    # Adjust column width to fit the content
    for column in ws.columns:
        max_length = 0
        column = list(column)
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(cell.value)
            except:
                pass
        adjusted_width = max_length + 2
        ws.column_dimensions[column[0].column_letter].width = adjusted_width

    for row in ws.iter_rows(min_row=2, min_col=4, max_col=4):
        for cell in row:
            cell.number_format = "DD/MM/YYYY"

    # Set the response to download the Excel file
    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = "attachment; filename=unit_members.xlsx"

    wb.save(response)

    return response


def admin_view_units(request):
    units_data = CustomUser.objects.exclude(id=request.user.id)
    unit_details = {}
    for user_info in units_data:

        member_count = UnitMembers.objects.filter(registered_user=user_info).count()

        unit_details.update({user_info: member_count})

    return render(request, "Admin/view_units.html", {"unit_details": unit_details})


def admin_view_officials(request, id):

    try:
        unit_officials = UnitOfficials.objects.get(registered_user__id=id)

        context = {"unit_officials": unit_officials}
        return render(request, "Admin/admin_view_officials.html", context)
    except:
        messages.warning(request, "No Officals Data Has Been Added")
        return redirect("admin_view_units")


def admin_view_councilors(request, id):
    unit_councilors = UnitCouncilor.objects.filter(registered_user__id=id)
    context = {"unit_councilors": unit_councilors}
    return render(request, "Admin/admin_view_councilors.html", context)


def admin_view_members(request, id):
    unit_members_data = {}
    unit_members = UnitMembers.objects.filter(registered_user__id=id)
    unit_members_count = unit_members.count()
    unit_name = ""
    for i in unit_members:
        # print(i.dob)
        dob = i.dob
        today = date.today()
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        unit_members_data.update({i: age})
        unit_name = i.registered_user.username
    print(unit_name)
    context = {
        "unit_members_data": unit_members_data,
        "unit_members_count": unit_members_count,
        "unit_name": unit_name,
    }
    return render(request, "Admin/admin_view_members.html", context)


def admin_print_form(request, id):

    unit_members_data = {}

    unit_details = UnitDetails.objects.filter(registered_user__id=id).first()
    unit_members = UnitMembers.objects.filter(registered_user__id=id).order_by("name")
    unit_officials = UnitOfficials.objects.filter(registered_user__id=id).first()
    unit_councilors = UnitCouncilor.objects.filter(registered_user__id=id)

    members_count = unit_members.count()
    members_amount = members_count * 10
    total_amount = members_amount + 100

    for i in unit_members:
        # print(i.dob)
        dob = i.dob
        today = date.today()
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        unit_members_data.update({i: age})
        unit_name = i.registered_user.username

    context = {
        "unit_details": unit_details,
        "unit_members_data": unit_members_data,
        "unit_officials": unit_officials,
        "unit_councilors": unit_councilors,
        "councilors_count": unit_councilors.count(),
        "members_count": members_count,
        "members_amount": members_amount,
        "total_amount": total_amount,
    }

    return render(request, "Admin/admin_print_form.html", context)
