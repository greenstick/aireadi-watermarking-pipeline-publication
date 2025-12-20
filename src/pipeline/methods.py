#####
# Imports
#####
import base64
import csv
import datetime
import json
import logging
from math import floor
import os
import re
import subprocess
import tempfile
import time

from pandas import read_csv
from sys import stdout
from typing import Any, Dict, Tuple

from functools import partial
from multiprocessing import Pool

# TODO: Abstract direct Azure usage to util.azure_methods
from azure.identity import DefaultAzureCredential
from azure.mgmt.storage import StorageManagementClient
from azure.mgmt.storage.models import LocalUser
from azure.storage.blob import (
    BlobServiceClient,
    ContainerClient,
    ContainerSasPermissions,
    generate_container_sas,
)
from azure.communication.email import EmailClient
from azure.core.exceptions import HttpResponseError
from watermarking import Watermarker

import util.config as config
from database.interface import select_query, insert_query, update_query
from database.queries import (
    user_details_for_alert,
    user_details_pending_request,
    select_request_user_id,
    insert_download_file,
    update_request_key,
    update_request_uri,
    update_request_status,
)
from datatypes.exceptions import WrappingException, ResourceError
from util.package import package_root


#####
# Global Set Up
#####
logging.basicConfig(stream=stdout, level=logging.INFO)

_watermarker_instance = None


#####
# Azure Method Definitions
#####
def _get_blob_service_client(connection_string: str) -> BlobServiceClient:
    """Get the BlobServiceClient for a Azure Storage Account"""
    try:
        bsc = BlobServiceClient.from_connection_string(connection_string)
    except BaseException as e:
        msg = f"Failed to connect to BlobServiceClient using string: {str}"
        logging.error(msg)
        raise e
    return bsc


def _get_request_client(request_id: str):
    bsc = _get_blob_service_client(config.AIREADI_DST_CONNECTION_STRING)
    container_client = bsc.get_container_client(request_id)
    return container_client


def create_container(request_id):
    pass


def get_container_url(request_id):
    container_client = _get_request_client(request_id)
    return container_client.url


def upload_blob(request_id, path, data):
    container_client = _get_request_client(request_id)
    container_client.upload_blob(name=path, data=data, overwrite=True)


#####
# Module Method Definitions
#####
def prepare_container(storage_account_name, container_name) -> bool:
    """
    Creates a local user in an Azure storage account with a newly generated SSH key and read/list access to a container.

    Args:
        storage_account_name (str): Storage account name.
        container_name (str): Name of the storage container the user will have access to.

    Return:
        bool: True if container was creater, otherwise False
    """

    # Get credentials using DefaultAzureCredential
    # credential = DefaultAzureCredential()

    # Construct the Blob service client
    try:
        blob_service_client = BlobServiceClient.from_connection_string(
            config.AIREADI_DST_CONNECTION_STRING
        )
    except BaseException as e:
        msg = f"Failed to connect to BlobServiceClient using string {config.AIREADI_DST_CONNECTION_STRING}"
        logging.error(msg)
        raise e

    # Container client for checking and creating container
    try:
        container_client = blob_service_client.get_container_client(container_name)
    except TypeError as e:
        msg = f"Failed to get container client using name {container_name}"
        logging.error(msg)
        raise e

    # Create container if it doesn't exist
    if not container_client.exists():
        try:
            container_client.create_container()
        except BaseException as e:
            logging.critical(str(e))
            raise ResourceError(e)

    # Ensure that the container now exists
    if container_client.exists():
        logging.info(f"Successfully created container '{container_name}'")
    else:
        logging.critical(f"Failed to create container '{container_name}'")
        raise ResourceError(RuntimeError("Failed to create container"))

    return True


def test_container(download_uri: str) -> bool:
    """Test the connection to the Azure Blob Storage container

    Args:
        download_uri (str): The URI of the container to test

    Returns:
        BlobServiceClient: The BlobServiceClient for the container
    """
    try:
        container_client = ContainerClient.from_container_url(download_uri)

        # Check if the container exists
        logging.info(f"Testing connection to container {download_uri}")
        if not container_client.exists():
            logging.error(f"Container {download_uri} does not exist")
            return False
        logging.info(f"Successfully connected to container {download_uri}")
        return True
    except BaseException as e:
        logging.error(f"Failed to connect to container {download_uri}: {str(e)}")
        raise ResourceError(e)


def create_user(
    subscription_id,
    resource_group,
    storage_account_name,
    username,
    container_name,
    ssh_key,
) -> bool:
    """Creates the local user account that will be used for SFTP

    Args:
        subscription_id (str): Azure subscription id
        resource_group (str): Azure resource group
        storage_account_name (str): Azure storage account
        username (str): username for the local user
        container_name (str): container the local user will have access to
        ssh_key (str): ssh public key

    Return:
        bool: True if user was creater, otherwise False
    """
    try:
        client = StorageManagementClient(
            # TODO: configure authentication appropriately for environment
            credential=DefaultAzureCredential(),
            subscription_id=subscription_id,
        )
        client.local_users.create_or_update(
            resource_group_name=resource_group,
            account_name=storage_account_name,
            username=username,
            properties={
                "properties": {
                    "hasSshPassword": False,
                    "hasSshKey": True,
                    "homeDirectory": container_name + "/",
                    "permissionScopes": [
                        {
                            "permissions": "rl",
                            "resourceName": container_name,
                            "service": "blob",
                        },
                    ],
                    "sshAuthorizedKeys": [{"description": username, "key": ssh_key}],
                }
            },
        )
        user = client.local_users.get(
            username=username,
            account_name=storage_account_name,
            resource_group_name=resource_group,
        )

    except HttpResponseError as e:
        logging.critical(f"Failed to create user {username}: {str(e)}")
        raise ResourceError(e)
    except BaseException as e:
        logging.critical(
            f"Unexpected error while attempting to create user {username}: {str(e)}"
        )
        raise ResourceError(e)

    if isinstance(user, LocalUser):
        logging.info(f"Successfully created user {username}")
    else:
        logging.info(f"Failed creates user {username}")

    return user


def create_keys(username, account, req_id):
    """Generate a new SSH key pair (replace with desired key size)"""
    # TODO: Create separate "generate_keys" and "persist_keys" methods
    # TODO: Replace shell subprocess for key generation with sshkey-tools library
    with tempfile.TemporaryDirectory() as tmp:
        # Define key paths
        private_path = os.path.join(tmp, f"{username}.key")
        public_path = os.path.join(tmp, f"{username}.key.pub")

        # Generate keys
        try:
            subprocess.run(
                [
                    "/usr/bin/ssh-keygen",
                    "-t",
                    "rsa",
                    "-b",
                    "4096",
                    "-N",
                    "",
                    "-f",
                    private_path,
                ],
                capture_output=True,
            )
        except Exception as e:
            logging.error(f"Failed to generate ssh key for request {req_id}")
            raise e

        # Read the keys into memory
        with open(private_path, "rb") as key_file:
            private_key = base64.b64encode(key_file.read().strip()).decode("utf-8")
            # Update the ssh key in the database
            uri = f"{account}.{username}@{account}.blob.core.windows.net"
            key_record = (uri, private_key, req_id)
            try:
                update_query(update_request_key, key_record)
            except WrappingException as e:
                logging.error(
                    f"Failed to update ssh key for request {req_id} in database"
                )
                raise e

        with open(public_path, "r", encoding="utf-8") as key_file:
            public_key = key_file.read()

    # Structure keys for return
    key_info = {"private_key": private_key, "public_key": public_key}
    return key_info


def create_sas_url(request_id):
    """Generate a SAS token for the container associated with the request

    Args:
        request_id (str): download_request.id
    """

    start_time = datetime.datetime.now(datetime.timezone.utc)
    expires_at = start_time + datetime.timedelta(days=config.CONTAINER_EXPIRY_DAYS)

    try:
        token = generate_container_sas(
            account_name=config.AIREADI_DST_ACCOUNT,
            container_name=request_id,
            permission=ContainerSasPermissions(read=True, list=True),
            account_key=config.AIREADI_DST_ACCOUNT_KEY,
            start=start_time,
            expiry=expires_at,
        )
    except WrappingException as e:
        logging.error(f"Failed to generate SAS token for request {request_id}")
        raise e

    record = (
        f"https://{config.AIREADI_DST_ACCOUNT}.blob.core.windows.net/{request_id}?{token}",
        floor(expires_at.timestamp()),
        request_id,
    )

    try:
        update_query(update_request_uri, record)
    except WrappingException as e:
        logging.error(
            f"Failed to update the download_uri for request {request_id} in database"
        )
        raise e

    return expires_at


def set_request_status(id, status):
    """Update the download_request to the PROCESSING status

    Args:
        id (str): download_request.id
        status (str): new status will be 'PROCESSING', 'READY', or 'EXPIRED'
    """
    # Attempt to update request status
    status_args = (
        status,
        id,
    )
    try:
        update_query(update_request_status, status_args)
    except WrappingException as e:
        logging.warn(f"Failed to update status for request {id} to {status}")
        raise e


def alert_user(request_id):
    """Send email notification to user with specific link

    Args:
        request_id (str): download_request.id
    """
    logging_prefix = f"alert_user@${request_id}"
    logging.info(f"${logging_prefix}: creating cursor")
    # Get the download request record from database
    try:
        download_request_record = select_query(
            "one", user_details_for_alert, (request_id,)
        )
    except WrappingException as e:
        logging.warn(f"Query failed to retrieve data required to alert user {id}")
        raise e

    logging.info(f"${logging_prefix}: creating client")
    # TODO: Look into error handling for EmailClient
    client = EmailClient.from_connection_string(config.CUSTOMCONNSTR_FAIRHUB_EMAIL)
    logging.info(f"${logging_prefix}: creating message")
    dataset = download_request_record[3].strip()

    # TODO: Abstract message
    message = {
        "senderAddress": config.SENDER_EMAIL_ADDRESS,
        "recipients": {
            "to": [{"address": download_request_record[0]}],
        },
        "content": {
            "subject": "AI-READI Dataset Download Ready",
            "plainText": f"""Hello { download_request_record[1] } { download_request_record[2] },

Your dataset from AI-READI is ready for download and has been stored in your Azure Storage Container. You can find details to access your dataset by logging in with the following link:

https://fairhub.io/datasets/{ dataset }/access/request/{ download_request_record[4].strip() }

Please login with the same credentials you used when you registered.

If you encounter any difficulty, please email aireadi-dac@ohsu.edu for assistance. 
""",
        },
    }
    logging.info(f"${logging_prefix}: sending message")
    # TODO: Error handling for begin_send failure
    client.begin_send(message)
    logging.info(f"${logging_prefix}: message sent")


def normalize_username(email):
    """Creates a username compatible with Azure local accounts

    Args:
        email (str): email of the user

    Returns:
        str: normalized username with only alphanum characters
    """

    pattern = re.compile(r"[\W_]+")
    return pattern.sub("", email).lower()


def get_download_request(request_id):
    """Retrieve the download request details from the database"""
    # Attempt to get download request information from database
    context = {}
    try:
        dl_request = select_query("one", user_details_pending_request, (request_id,))
        context = {
            "request_id": request_id,
            "dataset_id": dl_request[4],
            "email": dl_request[0],
            "folders": dl_request[1],
            "status": dl_request[2],
            "download_uri": dl_request[3],
        }
    except WrappingException as e:
        logging.error(
            f"Failed to get download request information from user {request_id}"
        )
        raise e

    return context


def get_request_user(request_id: str):
    """retrive the download_user_details for the download request

    Args:
        req_id (str): download request id
    """
    # Attempt to get user info for request from database
    try:
        result = select_query("one", select_request_user_id, (request_id,))
    except WrappingException as e:
        # TODO: Maybe remove try block and catch in parent context
        logging.warning(f"Failed to get user ID for request {request_id}")
        raise e
    return result[0]


def save_file_list(req_id: str, manifest: str):
    """Save the watermark-manifest contents to the database

    Args:
        req_id (str): download request id
        manifest (str): path to the manifest file
    """
    now = datetime.datetime.now()
    # TODO: ensure_readable_file
    # Upload `watermark-manifest.tsv` to the `watermark-manifest` container for record keeping
    with open(manifest, "rb") as data:
        upload_blob("watermark-manifests", f"{req_id}.tsv", data)

    rows = []
    with open(manifest, newline="", encoding="utf-8") as file:
        # TODO: Add error handling for csv.DictReader failure
        reader = csv.DictReader(file, delimiter="\t", quotechar='"')
        for row in reader:
            if row["include_on_filename"] == "True":
                row["created_at"] = now
                # Attempt to insert record of watermarked file into database
                file_record = (
                    now,
                    req_id,
                    row["identifier"],
                    row["seed"],
                    row["salt"],
                    row["input_file_hash"],
                    row["output_file_hash"],
                    row["input_file_path"],
                    row["output_file_path"],
                )
                rows.append(file_record)

    try:
        insert_query(query=insert_download_file, args=rows, bulk_insert=True)
    except WrappingException as e:
        logging.error("Failed to save file record for watermarked files")
        # TODO: What to do? Remove data? Set status to "ERROR"?
        raise e


def watermark(context: Dict, environment: Dict):
    """applies the watermarking to the files

    Args:
        !!req_id: request ID for the user and dataset
        !![folders]: data folders associated with the request

    Returns:
        str: string indicating success or fail
    """
    ### Setup
    # Parse parameters from context and environment
    request_id = context["request_id"]
    user_id = context["user_id"]
    folders = context["folders"]

    # Define local variables
    temp_dir = tempfile.TemporaryDirectory(dir=config.TMP_DIR)
    temp_dir_name = temp_dir.name

    if config.DEBUG:
        logging.info(
            f"DEBUG mode enabled - using fixed temp directory for request {request_id}"
        )
        temp_dir_name = os.path.join(config.TMP_DIR, "debug_wm_temp")
        os.makedirs(temp_dir_name, exist_ok=True)

    dest = os.path.join(temp_dir_name, request_id)
    source = os.path.join(config.SRC_DIR, context["dataset_id"])
    dataset_dir = "dataset"
    config_path = os.path.join(package_root, config.WM_CONFIG)
    watermark_manifest_file_path = os.path.join(temp_dir_name, "watermark-manifest.tsv")
    file_manifest_file_path = os.path.join(dest, "file-manifest.tsv")

    # Load Watermarking Config
    # TODO: ensure_readable_file(config_path)
    with open(config_path, "r", encoding="utf-8") as file_handle:
        wm_config = json.load(file_handle)
    # Set User ID as Seed
    wm_config["seed"] = user_id
    wm_config["identifier"] = user_id
    wm_config["dev"] = True

    ### Prepare for watermarking
    logging.info(f"Preparing to watermark files for request {request_id}")

    # TODO: ensure_writable_dir(nearest_parent(output_dir_root))
    logging.info(f"Creating staging directory for request {request_id}")
    os.makedirs(dest, exist_ok=True)

    ### Perform watermarking

    logging.info(f"Generating watermarks for request {request_id}")
    tic = time.perf_counter()
    total_tic = tic
    files_pos_args = []

    # TODO: ensure_readable_dir(source)
    logging.info(f"Reading files from {source} and will write to {dest}")
    for root, directories, file_names in os.walk(source, followlinks=True):
        output_root = root.replace(source, dest, 1)

        for directory in sorted(directories):
            # if the current directory is in the path of any of the requested
            # folders, or is the root dataset directory then create the
            # corresponding output directory.
            if set(os.path.join(root, directory).split(os.sep)) & set(folders) or (
                directory == dataset_dir
            ):
                os.makedirs(os.path.join(output_root, directory), exist_ok=True)

        for file_name in sorted(file_names):
            # Select files to watermark
            if set(os.path.join(root, file_name).split(os.sep)) & set(folders) or (
                os.path.basename(root) == dataset_dir
            ):
                input_file_path = os.path.join(root, file_name)
                output_file_path = os.path.join(output_root, file_name)
                file_pos_args = (user_id, dest, input_file_path, output_file_path)
                files_pos_args.append(file_pos_args)

    logging.info(f"os.walk completed in {time.perf_counter()-tic} seconds")
    tic = time.perf_counter()

    chunk_size = config.WM_CHUNK_SIZE or max(
        1, len(files_pos_args) // (config.WM_PROCESSES * 16)
    )
    logging.info(f"Applying watermarks to {len(files_pos_args)} files")
    processed_files = 0

    with open(watermark_manifest_file_path, "w", encoding="utf-8") as wm_file_handle:
        with open(file_manifest_file_path, "w", encoding="utf-8") as fm_file_handle:

            watermark_writer = csv.DictWriter(
                wm_file_handle,
                fieldnames=Watermarker.watermark_manifest_field_names,
                delimiter="\t",
            )
            file_writer = csv.DictWriter(
                fm_file_handle,
                fieldnames=Watermarker.file_manifest_field_names,
                delimiter="\t",
            )
            watermark_writer.writeheader()
            file_writer.writeheader()

            # Apply Watermarks in Parallel
            with Pool(
                config.WM_PROCESSES, initializer=init_worker, initargs=(wm_config,)
            ) as pool:

                watermark_results = pool.imap(
                    apply_watermark_to_file,
                    files_pos_args,
                    chunksize=chunk_size,
                )

                logging.info("Generating manifests")
                for watermark_manifest_row, file_manifest_row in watermark_results:
                    if watermark_manifest_row:
                        watermark_writer.writerow(watermark_manifest_row)
                    else:
                        logging.warning(
                            f"Status: No files were watermarked for request {request_id}, empty watermark-manifest"
                        )
                    if file_manifest_row:
                        file_writer.writerow(file_manifest_row)
                    else:
                        logging.warning(
                            f"Status: No files were watermarked for request {request_id}, empty watermark-manifest"
                        )
                    processed_files += 1

    logging.info(f"Processed {processed_files} files")
    logging.info(f"Watermarking completed in {time.perf_counter()-tic} seconds")
    tic = time.perf_counter()

    if config.DEBUG:
        logging.info(f"DEBUG mode enabled - skipping upload for request {request_id}")
        temp_dir.cleanup()

        logging.info(
            f"Total watermarking process completed in {time.perf_counter()-total_tic} seconds"
        )
        return

    ### Upload data to container and metadata to container and database
    # TODO: Error handling for subprocess call to get_container_url
    logging.info(f"Uploading watermarked blobs for request {request_id}")
    subprocess.run(
        [
            "azcopy",
            "copy",
            dest,
            context["download_uri"],
            "--recursive",
            "--log-level=ERROR",
        ]
    )

    logging.info(f"azcopy completed in {time.perf_counter()-tic} seconds")
    tic = time.perf_counter()

    logging.info(f"Saving file list for request {request_id}")
    try:
        save_file_list(request_id, watermark_manifest_file_path)
    except WrappingException as e:
        logging.error(
            f"Watermarking pipeline failed while persisting watermarked files for request {request_id}"
        )
        raise e

    logging.info(f"Upload completed in {time.perf_counter()-tic} seconds")

    # Clean up temporary directory
    temp_dir.cleanup()

    logging.info(
        f"Total watermarking process completed in {time.perf_counter()-total_tic} seconds"
    )

    return


def apply_watermark_to_file(
    args: Tuple[str, str, str, str],
) -> Tuple[Dict[str, Any], Dict[str, Any]]:

    user_id, output_dir_root, input_file_path, output_file_path = args
    try:
        watermark_manifest_row, file_manifest_row = _watermarker_instance.apply(
            user_id,  # Identifier
            input_file_path,
            output_file_path,
            output_dir_root,
        )
    except BaseException as e:
        logging.error(
            f"Watermarking failed for file {input_file_path}, part of request {user_id}"
        )
        logging.error(str(e))
        raise e

    return watermark_manifest_row, file_manifest_row


def init_worker(
    config: Dict[str, Any] = {},
):
    """Initialize a Watermarker instance for use in multiprocessing

    Args:
        config (Dict): Watermarker configuration dictionary
    """
    global _watermarker_instance
    _watermarker_instance = Watermarker(config=config)
