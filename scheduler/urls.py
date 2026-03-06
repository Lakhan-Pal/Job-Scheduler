from django.urls import path
from .views import create_job,list_jobs,job_detail,home

urlpatterns = [
    path("", home),
    path("jobs/create/", create_job),
    path("jobs/", list_jobs),
    path("jobs/<uuid:job_id>/", job_detail),

]