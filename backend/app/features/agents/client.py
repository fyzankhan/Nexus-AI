from functools import lru_cache

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import FunctionTool, PromptAgentDefinition
from azure.identity import ClientSecretCredential, DefaultAzureCredential

from app.core.config import get_settings
from .tools import TOOL_DEFINITIONS


def _get_credential():
    settings = get_settings()
    if all((settings.azure_tenant_id, settings.azure_client_id, settings.azure_client_secret)):
        return ClientSecretCredential(
            tenant_id=settings.azure_tenant_id,
            client_id=settings.azure_client_id,
            client_secret=settings.azure_client_secret,
        )
    return DefaultAzureCredential()


@lru_cache
def get_foundry_runtime() -> tuple[AIProjectClient, object, object]:
    settings = get_settings()
    if not settings.foundry_project_endpoint or not settings.foundry_model_deployment:
        raise RuntimeError("Foundry Agent Service is not configured. Set FOUNDRY_PROJECT_ENDPOINT and FOUNDRY_MODEL_DEPLOYMENT.")
    credential = _get_credential()
    project = AIProjectClient(endpoint=settings.foundry_project_endpoint, credential=credential)
    tools = [FunctionTool(name=definition["name"], description=definition["description"], parameters=definition["parameters"], strict=definition["strict"]) for definition in TOOL_DEFINITIONS]
    agent = project.agents.create_version(agent_name=settings.foundry_agent_name, definition=PromptAgentDefinition(model=settings.foundry_model_deployment, instructions="You are Nexus AI Enterprise Assistant. Use the available tools for employee and leave questions. For IT support tickets, gather all required details and request user confirmation; never claim a ticket was created until the tool result confirms it. Keep responses concise and clear.", tools=tools))
    openai = project.get_openai_client(agent_name=agent.name)
    return project, openai, agent
