from azure.identity import ClientSecretCredential, DefaultAzureCredential

from .config import get_settings


def get_token_credential():
    settings = get_settings()
    if all((settings.azure_tenant_id, settings.azure_client_id, settings.azure_client_secret)):
        return ClientSecretCredential(settings.azure_tenant_id, settings.azure_client_id, settings.azure_client_secret)
    return DefaultAzureCredential()
