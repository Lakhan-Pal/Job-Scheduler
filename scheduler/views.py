from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from .models import Job
from .serializers import JobSerializer
from django.shortcuts import render
from django.utils.dateparse import parse_datetime
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework.permissions import AllowAny
from rest_framework.decorators import api_view, permission_classes

def home(request):
    return render(request,"index.html")

@api_view(['POST'])
@permission_classes([AllowAny])
def create_job(request):

    name                = request.data.get("name")
    payload             = request.data.get("payload", {})
    schedule_type       = request.data.get("schedule_type")
    run_at              = request.data.get("run_at")
    interval_seconds    = request.data.get("interval_seconds")
    max_retries         = request.data.get("max_retries", 0)

    if not name:
        return Response({"error": "Job name required"},status=status.HTTP_400_BAD_REQUEST)

    if schedule_type not in ["one_time", "interval"]:
        return Response({"error": "Invalid schedule_type"},status=status.HTTP_400_BAD_REQUEST)

    if schedule_type == "one_time":

        if not run_at:
            return Response({"error": "run_at required"},status=status.HTTP_400_BAD_REQUEST)
        
        run_at = parse_datetime(run_at)

        if not run_at:
            return Response({"error": "Invalid datetime format"},status=status.HTTP_400_BAD_REQUEST)

        if timezone.is_naive(run_at):
            run_at = timezone.make_aware(run_at)

        if run_at <= timezone.now():
            return Response({"error": "run_at must be in future"},status=status.HTTP_400_BAD_REQUEST)

        next_run_at = run_at

    else:

        if not interval_seconds:
            return Response({"error": "interval_seconds required"},status=status.HTTP_400_BAD_REQUEST)

        if int(interval_seconds) <= 0:
            return Response({"error": "interval_seconds must be greater than 0"},status=status.HTTP_400_BAD_REQUEST)

        run_at = None
        next_run_at = timezone.now()

    job = Job.objects.create(
        name=name,
        payload=payload,
        schedule_type=schedule_type,
        run_at=run_at,
        interval_seconds=interval_seconds,
        max_retries=max_retries,
        next_run_at=next_run_at
    )

    serializer = JobSerializer(job)

    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
def list_jobs(request):

    status_filter = request.GET.get("status")

    jobs = Job.objects.all()

    if status_filter:
        jobs = jobs.filter(status=status_filter)

    serializer = JobSerializer(jobs, many=True)

    return Response(serializer.data)


@api_view(['GET'])
def job_detail(request, job_id):

    try:
        job = Job.objects.get(id=job_id)

    except Job.DoesNotExist:
        return Response({"error": "Job not found"},status=status.HTTP_404_NOT_FOUND)

    serializer = JobSerializer(job)

    return Response(serializer.data)