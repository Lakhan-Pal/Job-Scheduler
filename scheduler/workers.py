import time
import random

from django.utils import timezone
from django.db import transaction

from .models import Job, JobExecution


POLL_INTERVAL = 5


def start_worker():

    print("Worker started...")
    recover_stuck_jobs()

    while True:

        try:
            process_jobs()

        except Exception as e:
            print("Worker error:", e)

        time.sleep(POLL_INTERVAL)

def process_jobs():

    now = timezone.now()

    jobs = Job.objects.filter(
        status="SCHEDULED",
        next_run_at__lte=now
    )[:5]

    for job in jobs:
        execute_job(job)


def execute_job(job):

    try:

        with transaction.atomic():

            job = Job.objects.select_for_update().get(id=job.id)

            if job.status != "SCHEDULED":
                return

            job.status = "RUNNING"
            job.last_run_at = timezone.now()
            job.save()

        execution = JobExecution.objects.create(
            job=job,
            attempt_number=job.retry_count + 1,
            started_at=timezone.now()
        )

        simulate_job()

        execution.status = "SUCCESS"
        execution.finished_at = timezone.now()
        execution.save()

        if job.schedule_type == "interval":

            job.next_run_at = timezone.now() + timezone.timedelta(
                seconds=job.interval_seconds
            )

            job.status = "SCHEDULED"

        else:

            job.status = "COMPLETED"

        job.save()

    except Exception as e:

        handle_failure(job, execution, str(e))


def simulate_job():

    sleep_time = random.randint(1, 3)

    time.sleep(sleep_time)

    if random.random() < 0.3:
        raise Exception("Random failure occurred")


def handle_failure(job, execution, error):

    execution.status = "FAILED"
    execution.error_message = error
    execution.finished_at = timezone.now()
    execution.save()

    job.retry_count += 1

    if job.retry_count > job.max_retries:

        job.status = "FAILED"

    else:

        job.status = "SCHEDULED"
        job.next_run_at = timezone.now() + timezone.timedelta(seconds=10)

    job.save()

def recover_stuck_jobs():

    stuck_jobs = Job.objects.filter(status="RUNNING")

    for job in stuck_jobs:

        job.status = "SCHEDULED"
        job.save()

    print("Recovered stuck jobs:", stuck_jobs.count())