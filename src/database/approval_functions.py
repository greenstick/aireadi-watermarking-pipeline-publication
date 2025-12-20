from alembic_utils.pg_function import PGFunction

approve_request = PGFunction(
    schema="download",
    signature="approve_request(requestid char(36), note text)",
    definition="""
    RETURNS integer AS $$
    DECLARE
        update_date bigint := CAST(EXTRACT(epoch FROM CURRENT_TIMESTAMP) AS BIGINT);
    BEGIN
        UPDATE download.download_request_approval a
        SET approval_status = 'APPROVED', 
        updated_on = update_date,
        updated_by = CURRENT_USER,
        status_notes = note
        WHERE a.id in (
            SELECT r.approval_id FROM download.download_request r WHERE r.id = requestid
        );

        RETURN 1;
    END;
    $$ LANGUAGE plpgsql;
    """,
)

deny_request = PGFunction(
    schema="download",
    signature="deny_request(requestid char(36), note text)",
    definition="""
    RETURNS integer AS $$
    DECLARE
        update_date bigint := CAST(EXTRACT(epoch FROM CURRENT_TIMESTAMP) AS BIGINT);
    BEGIN
        UPDATE download.download_request_approval a
        SET approval_status = 'NOT_APPROVED', 
        updated_on = update_date,
        updated_by = CURRENT_USER,
        status_notes = note
        WHERE a.id in (
            SELECT r.approval_id FROM download.download_request r WHERE r.id = requestid
        );

        UPDATE download.download_request 
        SET status = 'EXPIRED', 
        updated_on = update_date 
        WHERE id = requestid;

        RETURN 1;
    END;
    $$ LANGUAGE plpgsql;
    """,
)
