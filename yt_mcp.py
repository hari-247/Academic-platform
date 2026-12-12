
"""
Youtube MCP Server client for enhanced web search capabilities.
"""
import logging
from mcp import stdio_client, StdioServerParameters
from strands.tools.mcp import MCPClient
from dotenv import load_dotenv
import os
import sys

# Create module logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


class YoutubeMCP:
    """MCP client wrapper for Youtube AI web search."""
    
    def __init__(self):
        load_dotenv()
        self.api_key = os.getenv("YOUTUBE_API_KEY")
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        
        if not self.api_key:
            logger.warning("⚠️  YOUTUBE_API_KEY not found in AWS Secrets Manager or .env")
        else:
            logger.debug("✅ Youtube API key loaded")
    
        
    def create_youtube_mcp_client(self) -> MCPClient:
        """
        Create MCP client for Youtube AI search.
        Uses stdio transport with npx mcp-remote to connect to Youtube's hosted MCP server.
        
        Returns:
            MCPClient: Configured MCP client for Youtube AI
            
        Raises:
            ValueError: If YOUTUBE_API_KEY is not configured
        """
        if not self.api_key:
            raise ValueError(
                "YOUTUBE_API_KEY not found. Please set it in your environment or secrets manager."
            )
        
        logger.info("🔧 Creating Youtube AI MCP client via npx mcp-remote")
        
        return MCPClient(
            transport_callable=lambda: stdio_client(
                StdioServerParameters(
                    command=sys.executable,
                    args=[os.path.join(self.base_dir, "youtube_server.py")],
                    env={
                        "YOUTUBE_API_KEY": self.api_key,
                        "PYTHONPATH": self.base_dir
                    }   
                )
            )
        )
