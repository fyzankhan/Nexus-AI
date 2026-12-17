from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "Nexus AI API"
    environment: str = "development"
    database_url: str = "postgresql+psycopg://nexus:nexus@localhost:5432/nexus_ai"
    frontend_url: str = "http://localhost:5173"
    azure_openai_endpoint: str = ""
    azure_openai_api_key: str = ""
    azure_openai_api_version: str = "2024-10-21"
    azure_openai_deployment: str = ""
    azure_openai_timeout_seconds: float = 60.0
    azure_openai_embedding_deployment: str = ""
    azure_openai_embedding_dimensions: int = 1536
    azure_storage_connection_string: str = ""
    azure_storage_account_url: str = ""
    azure_storage_use_managed_identity: bool = False
    azure_storage_container: str = "nexus-documents"
    azure_search_endpoint: str = ""
    azure_search_api_key: str = ""
    azure_search_use_managed_identity: bool = False
    azure_openai_use_managed_identity: bool = False
    azure_search_index: str = "nexus-document-chunks"
    document_chunk_size: int = 1200
    document_chunk_overlap: int = 200
    rag_top_k: int = 5
    rag_search_mode: str = "hybrid"
    rag_semantic_configuration: str = ""
    rag_minimum_score: float = 0.0
    foundry_project_endpoint: str = ""
    foundry_agent_name: str = "nexus-enterprise-assistant"
    foundry_model_deployment: str = ""
    foundry_timeout_seconds: float = 60.0
    # Optional service-principal credentials for non-interactive environments.
    # When omitted, DefaultAzureCredential uses the local Azure CLI identity.
    azure_tenant_id: str = ""
    azure_client_id: str = ""
    azure_client_secret: str = ""
    applicationinsights_connection_string: str = ""
    model_input_cost_per_1k: float = 0.0
    model_output_cost_per_1k: float = 0.0
    evaluation_enabled: bool = True
    auth_enabled: bool = False
    entra_tenant_id: str = ""
    entra_api_audience: str = ""
    entra_admin_role: str = "Nexus.Admin"
    entra_employee_role: str = "Nexus.Employee"
    max_upload_size_bytes: int = 10 * 1024 * 1024
    rate_limit_requests_per_minute: int = 120
    rate_limit_auth_requests_per_minute: int = 30
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")

@lru_cache
def get_settings() -> Settings:
    return Settings()
