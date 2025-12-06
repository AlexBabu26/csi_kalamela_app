from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from conference.views import (conference_admin_home_page,
                              conference_login,
                              conference_logout)
from conference.admin_views import (view_district_official,
                                    create_conference,
                                    update_conference,
                                    delete_conference,
                                    update_district_official,
                                    delete_district_official,
                                    all_conference_info,
                                    
                                    add_delegate_officials,
                                    view_all_members,
                                    admin_payment_info
                                    )

from conference.official_views import(view_conference,
                                      add_deligates,
                                      view_delegates_official,
                                      official_make_conference_payment,
                                      remove_conference_member,
                                      all_conference_info_official)

urlpatterns = [
     path("conference_home_page/",
          conference_admin_home_page,
          name="conference_home_page"),
     path("conference_login/",
          conference_login,
          name="conference_login"),
     path("conference_logout/",
          conference_logout,
          name="conference_logout"),
     
     path('all_conference_info/<int:conference_id>/',
          all_conference_info,
          name="all_conference_info"),
     
     path("create_conference/",
          create_conference,
          name="create_conference"),
     path('conferences/update/<int:conference_id>/',
          update_conference,
          name='update_conference'),
     path('conferences/delete/<int:conference_id>/',
          delete_conference,
          name='delete_conference'),
     
     path("view_all_members/<int:conference_id>/<int:district_id>/",
          view_all_members,
          name="view_all_members"),
     path("add_delegate_officials/",
          add_delegate_officials,
          name='add_delegate_officials'),

     path("add_conference_official/",
          view_district_official,
          name="add_conference_official"),
     path("district_official/update/<int:user_id>/",
          update_district_official,
          name="update_district_official"),
     path("district_official/delete/<int:user_id>/",
          delete_district_official,
          name="delete_district_official"),
     
     path("official_view_conference/",
          view_conference,
          name="official_view_conference"),
     path("official_add_delegates/<int:member_id>/",
          add_deligates,
          name="official_add_delegates"
          ),
     path("view_delegates_official/",
          view_delegates_official,
          name="view_delegates_official"),
     
     path("official_make_conference_payment/",
          official_make_conference_payment,
          name="official_make_conference_payment"),
     
     path("remove_conference_member/<int:member_id>/",
          remove_conference_member,
          name="remove_conference_member"),
     
     path('all_conference_info_official/',
          all_conference_info_official,
          name="all_conference_info_official"),
     
     path('admin_payment_info/<int:conference_id>/',
          admin_payment_info,
          name="admin_payment_info"),
]
