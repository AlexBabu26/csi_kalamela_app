from django.shortcuts import (render,
                              redirect)
from django.contrib.auth import (logout,
                                 login)
from django.db.models import Q
from django.contrib import messages

from auth_app.models import CustomUser,ClergyDistrict

from conference.models import (
    Conference,
    ConferenceRegistrationData,
)

from conference.forms import ConferenceForm


# from conference.forms import LoginForm
# Create your views here.


def conference_admin_home_page(request):
    conference = Conference.objects.all()
    districts = ClergyDistrict.objects.all()
    conference_form = ConferenceForm()
    context = {
        'conferences': conference,
        'form': conference_form,
        'districts':districts,
    }
    return render(request,
                  'Conference/conference_admin/conference_admin_home.html',
                  context)


def conference_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        try:
            user = CustomUser.objects.filter(username=username).first()
            print("first try block:", user)

            if user.check_password(password):
                if user is not None:
                    print("user found")
                    try:
                        if user.user_type == "1":
                            login(request, user)
                            return redirect("conference_home_page")
                        
                        elif user.user_type == "3":
                            login(request, user)
                            print("Unit Official. user login...")

                            return redirect("official_view_conference")
                        else:
                            messages.error(
                                request,
                                "Invalid User Credentials (No user found)"
                            )
                        return redirect("conference_login")
                    except Exception as e:
                        print(print(str(e)))
                        pass
            else:
                messages.error(request, "Invalid Password")
                return redirect("conference_login")
        except Exception as e:
            messages.error(request, "No User Found")
            return redirect("conference_login")
    return render(request,
                  "Conference/conference_login.html")


def conference_logout(request):
    logout(request)
    return redirect("conference_login")

# def create_district_official(request):
    
    
