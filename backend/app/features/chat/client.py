from functools import lru_cache

from openai import AzureOpenAI

from app.core.config import get_settings


@lru_cache
def get_azure_client() -> AzureOpenAI:
    settings = get_settings()
    if not settings.azure_openai_endpoint or not settings.azure_openai_api_key or not settings.azure_openai_deployment:
        raise RuntimeError("Azure OpenAI is not configured. Set AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY, and AZURE_OPENAI_DEPLOYMENT.")
    return AzureOpenAI(
        api_key=settings.azure_openai_api_key,
        azure_endpoint=settings.azure_openai_endpoint,
        api_version=settings.azure_openai_api_version,
        azure_deployment=settings.azure_openai_deployment,
        timeout=settings.azure_openai_timeout_seconds,
        max_retries=2,
    )
