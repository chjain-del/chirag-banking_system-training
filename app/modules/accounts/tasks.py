from app.celery_app import celery_app
from app.core.email import send_account_approved_email
from app.utils.logger import get_logger
from app.database.connection import SessionLocal
from app.modules.accounts.model import Account
from app.modules.users.model import User
from app.modules.banks.model import Bank
from app.modules.branches.model import Branch
from app.modules.profiles.model import Profile

logger = get_logger(__name__)


@celery_app.task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3}
)
def send_account_approved_email_task(
    self,
    customer_email: str,
    account_number: str
):
    send_account_approved_email(
        customer_email,
        account_number
    )

# @celery_app.task(
#     bind=True,
#     autoretry_for=(Exception,),
#     retry_backoff=True,
#     retry_kwargs={"max_retries": 3}
# )
# def test_celery_retry(self):

#     print(f"Task attempt: {self.request.retries}")

#     raise Exception("Testing Celery retry mechanism")    

# @celery_app.task
# def scheduled_demo_task():
#     logger.info("Celery Beat scheduled task executed successfully!")
#     print("Scheduled task is running...")

@celery_app.task
def generate_daily_pending_accounts_report():

    db = SessionLocal()

    try:
        pending_count = (
            db.query(Account)
            .filter(Account.status == "pending")
            .count()
        )

        logger.info(
            f"Daily Report: Total pending accounts = {pending_count}"
        )

        print(f"Total pending accounts: {pending_count}")

        return pending_count

    except Exception:
        logger.exception("Failed to generate daily pending accounts report")
        raise

    finally:
        db.close()