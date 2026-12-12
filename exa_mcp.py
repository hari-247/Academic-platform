"""
Exa AI MCP Server client for enhanced web search capabilities.
"""
import logging
from mcp import stdio_client, StdioServerParameters
from strands.tools.mcp import MCPClient
from dotenv import load_dotenv
import os

# Create module logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


class ExaMCP:
    """MCP client wrapper for Exa AI web search."""
    
    def __init__(self):
        load_dotenv()
        self.api_key = os.getenv("EXA_API_KEY")
        
        if not self.api_key:
            logger.warning("⚠️  EXA_API_KEY not found in AWS Secrets Manager or .env")
        else:
            logger.debug("✅ Exa API key loaded")
        
        # Tools to enable: web_search_exa for all agents, get_code_context_exa for CVE remediation
        self.tools = "web_search_exa,get_code_context_exa"
        self.server_url = f"https://mcp.exa.ai/mcp?exaApiKey={self.api_key}&tools={self.tools}"
        
        logger.debug("Exa AI Configuration:")
        logger.debug(f"  Server URL: {self.server_url}")
        logger.debug(f"  API Key: {'***' if self.api_key else '(empty)'}")
        logger.debug(f"  Enabled Tools: {self.tools}")
        
    def create_exa_mcp_client(self) -> MCPClient:
        """
        Create MCP client for Exa AI search.
        Uses stdio transport with npx mcp-remote to connect to Exa's hosted MCP server.
        
        Returns:
            MCPClient: Configured MCP client for Exa AI
            
        Raises:
            ValueError: If EXA_API_KEY is not configured
        """
        if not self.api_key:
            raise ValueError(
                "EXA_API_KEY not found. Please set it in your environment or secrets manager."
            )
        
        logger.info("🔧 Creating Exa AI MCP client via npx mcp-remote")
        
        return MCPClient(
            transport_callable=lambda: stdio_client(
                StdioServerParameters(
                    command="npx",
                    args=["-y", "mcp-remote", self.server_url],
                )
            )
        )