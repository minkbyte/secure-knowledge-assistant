import asyncio

from mcp.server.fastmcp import FastMCP

from app.mcp.tools import MCPTools

mcp = FastMCP("secure-knowledge-assistant")
tools = MCPTools()


@mcp.tool()
def search_knowledge(query: str) -> dict:
    """Search authorized internal documents using a natural-language query."""
    return tools.search_knowledge(query)


@mcp.tool()
def get_document_section(document_id: str, section_id: str) -> dict:
    """Retrieve a complete document section if the authenticated team is authorized."""
    return tools.get_document_section(document_id, section_id)


@mcp.tool()
def list_sources() -> dict:
    """List knowledge sources available to the authenticated team."""
    return tools.list_sources()


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()