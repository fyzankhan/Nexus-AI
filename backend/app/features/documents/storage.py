from functools import lru_cache

from azure.storage.blob import BlobServiceClient, ContentSettings

from app.core.config import get_settings


@lru_cache
def get_blob_service() -> BlobServiceClient:
    connection_string = get_settings().azure_storage_connection_string
    if not connection_string:
        raise RuntimeError("Azure Blob Storage is not configured. Set AZURE_STORAGE_CONNECTION_STRING.")
    return BlobServiceClient.from_connection_string(connection_string)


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
