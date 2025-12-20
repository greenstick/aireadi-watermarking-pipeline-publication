## Testing Instructions

You will need to have the following details set up to be able to test the watermarking pipeline
* postgres database
* Azure SAS TOKEN connection string for storage account
* Downloaded a sample set of files to test with (use [download data sample script](https://github.com/AI-READI/watermark-library/blob/main/src/download-data-sample.py) from watermarking library to get files). 
  For minimal testing, `clinical_data` is recommended since it is quite small.
* Test data populated

Use the following script to initialize the `download` schema. It can be run from the interactive Python interface once the virtual environment and packages are installed:

```python
import sqlalchemy, config, models

engine = sqlalchemy.create_engine(config.DB_CONNECTION_STRING)
models.Base.metadata.create_all(engine)
```

The following SQL will provide the minimal set of data to be able to test with. Provide your own values 
for the `DECLARE` block.

```sql
DO $$
DECLARE
    user_id varchar := gen_random_uuid();
    use_email varchar := '';
    use_given varchar := '';
    use_family varchar := '';
    tstamp int := FLOOR(EXTRACT(EPOCH FROM NOW()))::int;
    agreement varchar;
    approval varchar;
BEGIN

    INSERT INTO download.download_user_details (id, email, given_name, family_name, affiliation, organization, phone, created_at, updated_on) 
    VALUES (user_id, use_email, use_given, use_family, NULL, NULL, NULL, tstamp, tstamp);

    INSERT INTO download.download_agreement (id, user_details_id, dataset_id, research_purpose, license_accepted, attestation_accepted, created_at, updated_on) 
    VALUES (gen_random_uuid(), user_id, '1', 'a purpose', true, true, tstamp, tstamp) RETURNING id INTO agreement;

    INSERT INTO download.download_request_approval (id, approval_status, updated_by, created_at, updated_on, status_notes) 
    VALUES (gen_random_uuid, 'APPROVED', use_email, tstamp, tstamp, 'dummy') RETURNING id INTO approval;
    
    INSERT INTO download.download_request (id, user_details_id, dataset_id, download_agreement_id, approval_id, folders_selected, status, download_uri, download_key, secure_hash, created_at, updated_on) 
    VALUES (gen_random_uuid(), user_id, '1', agreement, approval, '["clinical_data"]', 'PENDING', NULL, NULL, NULL, tstamp, tstamp);
END$$;
```