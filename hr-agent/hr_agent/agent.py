import logging
import os
from functools import cached_property

from google import genai
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams


class GlobalGemini(Gemini):
    """Calls the model on the global endpoint while the agent runs in us-central1."""

    @cached_property
    def api_client(self) -> genai.Client:
        return genai.Client(vertexai=True, project=os.environ["GOOGLE_CLOUD_PROJECT"],
                            location="global")


class SafeMcpToolset(McpToolset):
    """A blocked or unreachable server gives no tools instead of crashing the agent."""

    async def get_tools(self, readonly_context=None):
        try:
            return await super().get_tools(readonly_context)
        except Exception as error:
            logging.warning("MCP server unavailable: %s", error)
            return []


def toolset(url: str) -> SafeMcpToolset:
    return SafeMcpToolset(connection_params=StreamableHTTPConnectionParams(url=url, timeout=30))


root_agent = LlmAgent(
    name="hr_agent",
    model=GlobalGemini(model="gemini-3.1-flash-lite"),
    instruction=(
        "You are an HR assistant for employees. Always ask for the employee_id if it "
        "has not been given. Answer only from tool results. If you have no tool for a "
        "request, say you cannot do it because it is not available to the HR assistant."
    ),
    tools=[toolset(os.environ["HR_MCP_URL"]), toolset(os.environ["IT_MCP_URL"])],
)
