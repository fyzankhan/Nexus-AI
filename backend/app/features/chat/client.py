from functools import lru_cache

from openai import AzureOpenAI

from app.core.config import get_settings
from app.core.azure_credentials import get_token_credential
from azure.identity import get_bearer_token_provider


@lru_cache
def get_azure_client() -> AzureOpenAI:
    settings = get_settings()
    if not settings.azure_openai_endpoint or (not settings.azure_openai_api_key and not settings.azure_openai_use_managed_identity):
        raise RuntimeError("Azure OpenAI is not configured. Set endpoint/key or enable managed identity.")
    options: dict[str, object] = {
        "azure_endpoint": settings.azure_openai_endpoint,
        "api_version": settings.azure_openai_api_version,
        "timeout": settings.azure_openai_timeout_seconds,
        "max_retries": 2,
    }
    if settings.azure_openai_use_managed_identity:
        options["azure_ad_token_provider"] = get_bearer_token_provider(get_token_credential(), "https://cognitiveservices.azure.com/.default")
    else:
        options["api_key"] = settings.azure_openai_api_key
    if settings.azure_openai_deployment:
        options["azure_deployment"] = settings.azure_openai_deployment
    return AzureOpenAI(
        **options,
    )


@lru_cache
def get_embedding_client() -> AzureOpenAI:
    settings = get_settings()
    if not settings.azure_openai_endpoint or (not settings.azure_openai_api_key and not settings.azure_openai_use_managed_identity):
        raise RuntimeError("Azure OpenAI is not configured. Set endpoint/key or enable managed identity.")
    options: dict[str, object] = {"azure_endpoint": settings.azure_openai_endpoint, "api_version": settings.azure_openai_api_version, "timeout": settings.azure_openai_timeout_seconds, "max_retries": 2}
    if settings.azure_openai_use_managed_identity:
        options["azure_ad_token_provider"] = get_bearer_token_provider(get_token_credential(), "https://cognitiveservices.azure.com/.default")
    else:
        options["api_key"] = settings.azure_openai_api_key
    return AzureOpenAI(
        **options,
    )
