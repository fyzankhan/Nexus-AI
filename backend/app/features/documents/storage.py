from functools import lru_cache

from azure.storage.blob import BlobServiceClient, ContentSettings
from app.core.azure_credentials import get_token_credential

from app.core.config import get_settings


@lru_cache
def get_blob_service() -> BlobServiceClient:
    connection_string = get_settings().azure_storage_connection_string
    if connection_string:
        return BlobServiceClient.from_connection_string(connection_string)
    settings = get_settings()
    if settings.azure_storage_use_managed_identity and settings.azure_storage_account_url:
        return BlobServiceClient(account_url=settings.azure_storage_account_url, credential=get_token_credential())
    raise RuntimeError("Azure Blob Storage is not configured. Set AZURE_STORAGE_CONNECTION_STRING or managed identity storage settings.")


def upload_blob(blob_name: str, data: bytes, content_type: str) -> None:
    client = get_blob_service()
    container = client.get_container_client(get_settings().azure_storage_container)
    container.create_container()
    container.upload_blob(blob_name, data, overwrite=True, content_settings=ContentSettings(content_type=content_type))


def download_blob(blob_name: str) -> bytes:
    client = get_blob_service()
    return client.get_blob_client(get_settings().azure_storage_container, blob_name).download_blob().readall()


def delete_blob(blob_name: str) -> None:
    client = get_blob_service()
    client.get_blob_client(get_settings().azure_storage_container, blob_name).delete_blob(delete_snapshots="include")
