SET search_path = 'download';
select r.id, 
  u.given_name, 
  family_name, 
  u.email,research_purpose ~ '(Diabetes|diabetes|diabetic|T2DM)' AS valid_purpose, 
  r.status, 
  ap.approval_status, 
  r.dataset_id, 
  to_timestamp(r.created_at) AS date_created, 
  to_timestamp(r.updated_on) AS updated, 
  json_array_length(folders_selected) AS num_datatypes, 
  folders_selected, 
  research_purpose,
  length(download_uri) > 0 as hasUri ,
  download_uri
FROM download_request r 
JOIN download_request_approval ap ON r.approval_id = ap.id 
JOIN download_user_details u ON r.user_details_id = u.id 
JOIN download_agreement a ON r.download_agreement_id = a.id 
WHERE status in ('PENDING' , 'PROCESSING')
AND ap.approval_status = 'APPROVED' 
AND r.download_uri is not null
ORDER BY r.created_at;
