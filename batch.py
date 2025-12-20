#####
# Imports
#####

from util.config import logger
from datatypes.exceptions import WrappingException
from pipeline.steps import (
    get_download_requests,
    load_request_context,
    prepare_environment,
    watermark_files,
    ready_request,
    handle_failure,
)

#####
# Helper Method Definition
#####


def run_pipeline(request_id: str):
    """Run the watermarking pipeline for a single request"""
    # Load Request Context
    try:
        context = load_request_context(request_id=request_id)
    except WrappingException as e:
        logger.error(f"Failed to load context for request {request_id}")
        handle_failure(request_id=request_id, step="load_request_context")
        raise e

    # Prepare Request Environment
    try:
        environment = prepare_environment(context)
    except WrappingException as e:
        logger.error(f"Failed to prepare environment for request {request_id}")
        handle_failure(
            request_id=request_id, step="prepare_environment", context=context
        )
        raise e

    # Watermark Files for Request
    try:
        watermark_files(context, environment)
    except BaseException as e:
        logger.error(f"Failed to watermark files for request {request_id}")
        logger.error(str(e))
        handle_failure(
            request_id=request_id, step="prepare_environment", context=context
        )
        raise e

    # Mark the Request as READY
    try:
        ready_request(context=context)
    except BaseException:
        logger.error(f"Failed to ready request {request_id}")
        handle_failure(request_id=request_id, step="ready_request", context=context)


#####
# Main Entry Point
#####
if __name__ == "__main__":
    requests = get_download_requests()

    for request_id in requests:
        try:
            run_pipeline(request_id=request_id[0])
        except BaseException as e:
            msg = f"Pipeline for request {request_id} failed with error {e}"
            msg += " - continuing request processing"
            logger.error(msg)

    logger.info("Pipeline complete, goodbye.")
