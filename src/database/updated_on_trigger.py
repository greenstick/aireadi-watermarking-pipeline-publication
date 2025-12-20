from alembic_utils.pg_function import PGFunction
from alembic_utils.pg_trigger import PGTrigger

download_update_on_trigger = PGFunction(
    schema="download",
    signature="update_on()",
    definition="""
    RETURNS TRIGGER AS $$
    DECLARE
        update_date bigint := CAST(EXTRACT(epoch FROM CURRENT_TIMESTAMP) AS BIGINT);
    BEGIN
        NEW.updated_on = update_date;
        RETURN NEW;
    END;
    $$ LANGUAGE plpgsql""",
)

download_agreement_updated_on = PGTrigger(
    schema="download",
    signature="download_agreement_updated_on",
    on_entity="download.download_agreement",
    definition="""
    BEFORE INSERT OR UPDATE ON download.download_agreement
    FOR EACH ROW EXECUTE FUNCTION download.update_on()
    """,
)

download_request_updated_on = PGTrigger(
    schema="download",
    signature="download_request_updated_on",
    on_entity="download.download_request",
    definition="""
    BEFORE INSERT OR UPDATE ON download.download_request
    FOR EACH ROW EXECUTE FUNCTION download.update_on()
    """,
)

download_request_approval_updated_on = PGTrigger(
    schema="download",
    signature="download_request_approval_updated_on",
    on_entity="download.download_request_approval",
    definition="""
    BEFORE INSERT OR UPDATE ON download.download_request_approval
    FOR EACH ROW EXECUTE FUNCTION download.update_on()
    """,
)

download_user_details_updated_on = PGTrigger(
    schema="download",
    signature="download_user_details_updated_on",
    on_entity="download.download_user_details",
    definition="""
    BEFORE INSERT OR UPDATE ON download.download_user_details
    FOR EACH ROW EXECUTE FUNCTION download.update_on()
    """,
)
