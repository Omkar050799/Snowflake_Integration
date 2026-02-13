# from __future__ import absolute_import
# import os
# from celery import Celery
# from dotenv import load_dotenv

# os.environ.setdefault(
#     "DJANGO_SETTINGS_MODULE",
#     os.getenv("DJANGO_SETTINGS_MODULE", "demoprj.settings.local")
# )

# # Create the Celery app.
# # app = Celery("demo_app")
# app = Celery("demoprj")

# app.config_from_object("django.conf:settings", namespace="CELERY")
# app.autodiscover_tasks()

# from celery.schedules import crontab

# app.conf.beat_schedule = {
#     "fetch_news_every_minute": {
#         "task": "demo_app.crons.sync_news_information.fetch_and_store_news",  # Correct path
#         "schedule": crontab(minute="*"),  # Every minute
#     },
# }

# @app.task(bind=True)
# def debug_task(self):
#     print("Request: {0!r}".format(self.request))

# @app.task
# def add(x, y):
#     print("Performing addition")
#     return x + y

# @app.task
# def sub(x, y):
#     print("Performing subtraction")
#     return x - y

import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    os.getenv("DJANGO_SETTINGS_MODULE", "demoprj.settings.local")
)

app = Celery("demoprj")

app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.beat_schedule = {
    "fetch_news_every_minute": {
        "task": "demo_app.crons.sync_news_information.fetch_and_store_news",
        "schedule": crontab(minute="*"),
    },
}

