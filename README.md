# Job Scheduler & Execution Engine (Django + DRF)

## Project Overview

This project implements a **Job Scheduler and Execution Engine API** using Django and Django REST Framework.

Users can create jobs that run either:

- **One-time jobs** (execute once at a specific time)
- **Interval jobs** (execute repeatedly after a given interval)

The system includes a **background worker** that periodically checks the database and executes due jobs.

The goal of this project is to demonstrate:

- Backend logic
- Retry mechanisms
- Concurrency handling
- Durable job execution

---

# Tech Stack

- Python
- Django
- Django REST Framework
- SQLite
- HTML / CSS / JavaScript 

---

# create virtual environment
python -m venv env

# activate environment
env\Scripts\activate

# install dependencies
pip install -r requirements.txt

# run migrations
python manage.py migrate

# start server
python manage.py runserver

# Run Worker from Django Shell
python manage.py shell

# Start the worker
from scheduler.workers import start_worker
start_worker()