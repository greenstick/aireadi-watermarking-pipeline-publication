#####
# SELECT Query Definitions
#####
# Get user details for a given request ID
user_details_for_alert = """
SELECT u.email, u.given_name, u.family_name, r.dataset_id, r.id
FROM download_request r 
JOIN download_user_details u on r.user_details_id = u.id 
WHERE r.id = %s"""

# Get request details for a given request ID where the status is PENDING
user_details_pending_request = """
SELECT u.email, r.folders_selected, r.status, r.download_uri, trim(r.dataset_id)
FROM download_request r 
JOIN download_user_details u on r.user_details_id = u.id
JOIN download_request_approval a on r.approval_id = a.id
WHERE r.id = %s 
AND status = 'PENDING' 
AND a.approval_status = 'APPROVED'"""

# Get user ID for a given request ID
select_request_user_id = """
SELECT user_details_id 
FROM download.download_request 
WHERE id = %s"""

# Get all request IDs
select_all_requests = """
SELECT r.id FROM download.download_request r 
JOIN download.download_user_details u on r.user_details_id = u.id 
JOIN download.download_agreement a on r.download_agreement_id = a.id 
JOIN download.download_request_approval ap on r.approval_id = ap.id
WHERE status = 'PENDING' 
and ap.approval_status = 'APPROVED' 
and license_accepted = true 
and attestation_accepted = true 
and r.download_uri is not null
order by r.created_at"""


#####
# INSERT Query Definitions
#####
# Insert records of watermarked files into download_files table
insert_download_file = """
INSERT into download_files (
    created_at,
    download_request_id,
    identifier,
    seed,
    salt,
    input_file_hash,
    output_file_hash,
    input_file_path,
    output_file_path)
values %s"""


#####
# UPDATE Query Definitions
#####
# Update ssh key in download_request table for given request ID
update_request_key = """
UPDATE download_request 
SET download_uri = %s, download_key = %s, 
updated_on = CAST(EXTRACT(epoch FROM now()) AS BIGINT)
WHERE id = %s"""

# Update uri in download_request table for given request ID
update_request_uri = """
UPDATE download_request 
SET download_uri = %s,
updated_on = CAST(EXTRACT(epoch FROM now()) AS BIGINT),
expires_at = %s
WHERE id = %s"""

# Update status in download_request table for given request ID
update_request_status = """
UPDATE download_request 
SET status = %s ,
updated_on = CAST(EXTRACT(epoch FROM now()) AS BIGINT)
WHERE id = %s"""
