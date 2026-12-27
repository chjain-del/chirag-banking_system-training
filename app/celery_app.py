from celery import Celery

from app.core.config import settings
from celery.schedules import crontab


celery_app = Celery(
    "banking_system",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.modules.accounts.tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=True,
)

# celery_app.conf.beat_schedule = {
#     "demo-task-every-minute": {
#         "task": "app.modules.accounts.tasks.scheduled_demo_task",
#         "schedule": 60.0,
#     },
# }

celery_app.conf.beat_schedule = {
    "daily-pending-accounts-report": {
        "task": "app.modules.accounts.tasks.generate_daily_pending_accounts_report",
        "schedule": crontab(hour=22, minute=35),
    },
}