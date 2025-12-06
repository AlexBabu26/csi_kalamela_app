from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views
from kalamela import kalamela_auth_views

urlpatterns = [
    path("admin/", admin.site.urls),
    # path("", views.landing, name="landing"),
    
    # for kalamela app only i am setting 'kalamela_home_page' as fist landing page, will change later when merge all apps. 
    path("",
         kalamela_auth_views.kalamela_home_page,
         name="kalamela_home_page"),
    path("base/", views.base, name="base"),
    # login_Path
    path("login/", views.login_page, name="login_page"),
    path("forgotPassword", views.forgot_password, name="forgot_password"),
    path("doLogin", views.do_login, name="doLogin"),
    path("do_logout", views.do_logout, name="do_logout"),
    path("add_registered_user", views.add_registered_user, name="add_registered_user"),
    path("get_unit_names", views.get_unit_names, name="get_unit_names"),
    path(
        "registration_success", views.registration_success, name="registration_success"
    ),

    # Custom Admin Urls Begins Here;
    path("admin_home_page/",
         views.admin_home_page,
         name="admin_home_page"),
    path(
        "admin_view_individual_units/<int:id>",
        views.admin_view_individual_units,
        name="admin_view_individual_units",
    ),
    path("admin_all_officials/",
         views.admin_all_officials,
         name="admin_all_officials"),
    path(
        "officials_export_to_excel/",
        views.officials_export_to_excel,
        name="officials_export_to_excel",
    ),
    path(
        "admin_all_councilors/",
        views.admin_all_councilors,
        name="admin_all_councilors"
    ),
    path(
        "councilors_export_to_excel/",
        views.councilors_export_to_excel,
        name="councilors_export_to_excel",
    ),
    path("admin_all_members/",
         views.admin_all_members,
         name="admin_all_members"),
    path(
        "export-to-excel/",
        views.member_export_to_excel,
        name="member_export_to_excel"
    ),
    path("admin_view_units/",
         views.admin_view_units,
         name="admin_view_units"),
    path(
        "admin_view_officials/<int:id>/",
        views.admin_view_officials,
        name="admin_view_officials",
    ),
    path(
        "admin_view_councilors/<int:id>/",
        views.admin_view_councilors,
        name="admin_view_councilors",
    ),
    path(
        "admin_view_members/<int:id>/",
        views.admin_view_members,
        name="admin_view_members",
    ),
    path("admin_print_form/<int:id>/",
         views.admin_print_form,
         name="admin_print_form"),

    # exportpage links starts here;
    path("admin_export_data/",
         views.admin_export_data,
         name="admin_export_data"),
    path(
        "admin_export_districtwise_officials_data/",
        views.admin_export_districtwise_officials_data,
        name="admin_export_districtwise_officials_data",
    ),
    path(
        "admin_export_unitwise_officials_data/",
        views.admin_export_unitwise_officials_data,
        name="admin_export_unitwise_officials_data",
    ),
    path(
        "admin_export_districtwise_councilors_data/",
        views.admin_export_districtwise_councilors_data,
        name="admin_export_districtwise_councilors_data",
    ),
    path(
        "admin_export_unitwise_councilors_data/",
        views.admin_export_unitwise_councilors_data,
        name="admin_export_unitwise_councilors_data",
    ),
    path(
        "admin_export_districtwise_members_data/",
        views.admin_export_districtwise_members_data,
        name="admin_export_districtwise_members_data",
    ),
    path(
        "admin_export_unitwise_members_data/",
        views.admin_export_unitwise_members_data,
        name="admin_export_unitwise_members_data",
    ),
    # export page links ends here.

    # Admin Conference URLs Begins Here
    
    path(
        "admin_home_confernce/",
        views.admin_home_conference,
        name="admin_home_conference"
    )

    # Admin Conference URLs Ends here

]
