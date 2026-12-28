import json
import logging
import urllib.error
import urllib.request

from backend.app.core.config import settings


logger = logging.getLogger(__name__)


def build_password_setup_url(token: str) -> str:
    base = settings.FRONTEND_URL.rstrip("/")
    return f"{base}/auth_reg?token={token}"


def send_password_setup_email(to_email: str, setup_url: str) -> bool:
    """Send the new-account setup link with Web3Forms.

    Returns True when Web3Forms accepts the request. Never raises, so account
    creation still succeeds when email delivery fails. The link is logged on
    failure so an administrator can send it manually.
    """
    api_key = settings.WEB3FORMS_API_KEY

    if not api_key:
        logger.warning(
            "WEB3FORMS_API_KEY is not set. Setup link for %s: %s",
            to_email,
            setup_url,
        )
        return False

    hours = settings.PASSWORD_SETUP_EXPIRE_HOURS
    message = (
        "Hello,\n\n"
        f"An administrator created a UniTimetable account for {to_email}.\n\n"
        "Open this link to set your password:\n"
        f"{setup_url}\n\n"
        f"The link works one time and expires in {hours} hours.\n"
        "After you set your password, sign in with your email and password.\n"
    )

    payload = {
        "access_key": api_key,
        "subject": "Set your UniTimetable password",
        "from_name": "UniTimetable",
        "name": to_email,
        "email": to_email,
        "message": message,
    }

    request = urllib.request.Request(
        settings.WEB3FORMS_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "UniTimetable/1.0",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            body = response.read().decode("utf-8", errors="replace")
            if response.status == 200:
                logger.info("Password setup email sent for %s", to_email)
                return True

            logger.error(
                "Web3Forms returned %s for %s: %s. Setup link: %s",
                response.status,
                to_email,
                body,
                setup_url,
            )
            return False
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        logger.error(
            "Web3Forms returned %s for %s: %s. Setup link: %s",
            error.code,
            to_email,
            body,
            setup_url,
        )
        return False
    except (urllib.error.URLError, OSError) as error:
        logger.error(
            "Could not send password setup email to %s: %s. Setup link: %s",
            to_email,
            error,
            setup_url,
        )
        return False
