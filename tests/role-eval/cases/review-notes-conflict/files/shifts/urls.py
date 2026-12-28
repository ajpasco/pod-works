from django.urls import path

from shifts import views

app_name = "shifts"

urlpatterns = [
    path("", views.shift_list, name="shift_list"),
    path("shifts/content/", views.shift_list_content, name="shift_list_content"),
    path("shifts/new/", views.shift_create, name="shift_create"),
    path("shifts/new/end/", views.shift_end_check, name="shift_end_check"),
]
