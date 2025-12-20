from typing import Dict, Optional

import util.config as config
from database.interface import select_query
from database.queries import select_all_requests
from datatypes.exceptions import WrappingException, QueryResultError
from pipeline.methods import (
    get_download_request,
    set_request_status,
    normalize_username,
    get_request_user,
    watermark,
    alert_user,
    create_sas_url,
)


def get_download_requests():
    """"""
    try:
        requests = select_query("all", select_all_requests)
    except QueryResultError:
        config.logger.info("No pending requests")
        requests = []
    return requests


def load_request_context(request_id: str):
    """"""
    config.logger.info(f'Loading context for request "{request_id}"')

    context = get_download_request(request_id)  # Includes request_id
    context["username"] = normalize_username(context["email"])
    context["user_id"] = get_request_user(request_id)
    set_request_status(request_id, "PROCESSING")

    return context


def prepare_environment(context: Dict):
    """"""
    request_id = context["request_id"]
    config.logger.info(f'Preparing environment for request "{request_id}"')

    environment = {}
    environment["container_client"] = context["download_uri"]

    return environment


def watermark_files(context: Dict, environment: Dict):
    """"""
    request_id = context["request_id"]
    config.logger.info(f'Watermarking files for request "{request_id}"')

    watermark(context=context, environment=environment)

    return


def ready_request(context: Dict):
    """"""
    request_id = context["request_id"]
    config.logger.info(f"Setting request {request_id} status to READY")

    try:
        set_request_status(request_id, "READY")
    except WrappingException:
        config.logger.error(f"Failed to set status to READY for request {request_id}")

    if config.DEBUG:
        config.logger.info(
            f"DEBUG mode enabled - skipping user alert for request {request_id}"
        )
        return

    config.logger.info(f"Sending user alerts for request {request_id}")
    try:
        alert_user(request_id)
    except WrappingException:
        config.logger.warn(f"Request {request_id} readied, but failed to notify user")


def cleanup(context: Dict):
    """"""
    pass


def handle_failure(request_id: str, step: str, context: Optional[Dict] = None):
    """"""
    pass
