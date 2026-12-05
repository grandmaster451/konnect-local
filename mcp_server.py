import json
from urllib.request import ProxyHandler, build_opener

from mcp.server.fastmcp import FastMCP


mcp = FastMCP("Konnect Local")
loopback = build_opener(ProxyHandler({}))


@mcp.tool()
def read_demo_snapshot() -> dict:
    """Read the checks last captured by the Konnect Local Chrome extension."""
    try:
        with loopback.open("http://127.0.0.1:8765/snapshot", timeout=2) as response:
            return json.load(response)
    except OSError as error:
        raise RuntimeError("Start the local bridge with python3 bridge.py.") from error


if __name__ == "__main__":
    mcp.run(transport="stdio")
