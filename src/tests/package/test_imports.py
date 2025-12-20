import importlib
import pytest


def check_imports(*names):
    """
    Helper to assert that each module or submodule can be imported.
    """
    for name in names:
        importlib.import_module(name)


@pytest.mark.package
def test_import_database():
    check_imports(
        "database",
        "database.interface",
        "database.queries",
        "database.interface.select_query",
        "database.queries.user_details_pending_request",
    )


@pytest.mark.package
def test_import_datatypes():
    check_imports(
        "datatypes",
        "datatypes.exceptions",
        "datatypes.exceptions.QueryFailedError",
    )


@pytest.mark.package
def test_import_pipeline():
    check_imports(
        "pipeline",
        "pipeline.methods",
        "pipeline.steps",
        "pipeline.methods.create_keys",
        "pipeline.steps.cleanup",
    )


@pytest.mark.package
def test_import_util():
    check_imports(
        "util",
        "util.azure_methods",
        "util.azure_methods.create_container",
    )


@pytest.mark.package
def test_import_tests():
    check_imports(
        "tests",
        "tests.package",
    )


@pytest.mark.package
def test_import_dependencies():
    check_imports(
        # Local package
        "watermarking",
        "watermarking.Watermarker",
        # Azure SDK
        "azure",
        "azure.identity.DefaultAzureCredential",
        "azure.mgmt.storage.StorageManagementClient",
        "azure.mgmt.storage.models.LocalUser",
        "azure.storage.blob.BlobServiceClient",
        "azure.communication.email.EmailClient",
        "azure.core.exceptions.HttpResponseError",
        # Psycopg2
        "psycopg2",
        "psycopg2.connect",
    )
