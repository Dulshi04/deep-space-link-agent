"""Connect to the Space's MCP server and list/call its tools (no LLM needed)."""
import sys
from smolagents import MCPClient

url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:7860/gradio_api/mcp/"
with MCPClient({"url": url, "transport": "streamable-http"}, structured_output=False) as tools:
    for t in tools:
        print("TOOL:", t.name, "-", t.description)
    crc_tool = next(t for t in tools if t.name == "crc")
    print(crc_tool(data_bits="1101011011", generator="10011"))
