"""Minimal MCP server — resources for food & mood logs; no tools or prompts yet."""

import logging
from pathlib import Path

import anyio
from mcp.server.lowlevel import Server
from mcp.server.lowlevel.helper_types import ReadResourceContents
from mcp.server.stdio import stdio_server
from mcp import types

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# RESOURCES — what they are and how to implement them
# ---------------------------------------------------------------------------
#
# A *resource* in MCP is a named piece of context the client can *read* by URI.
# Think of it like a document or file: the client asks "give me the contents of
# this URI" and the server returns text (or bytes). The client then uses that
# content as context for the LLM (e.g. "here's the user's food log").
#
# Two handlers you must implement:
#
# 1. list_resources  — "What URIs do you have?"
#    - Client calls resources/list.
#    - You return a list of types.Resource; each needs uri, name (required), description (optional).
#    - Use a custom URI scheme so you control the mapping, e.g. "personal-insights://food_log".
#
# 2. read_resource  — "Give me the contents of this URI."
#    - Client calls resources/read with a URI (e.g. from list_resources).
#    - You map that URI to your data (e.g. data/food_log.json), read the file, return contents.
#    - Return an iterable of ReadResourceContents(content=..., mime_type=...) so the
#      client knows it's JSON or text.
#
# Register with decorators: @server.list_resources() and @server.read_resource()
# (above async defs that take no args for list, and uri for read).
# ---------------------------------------------------------------------------

DATA_DIR = Path(__file__).resolve().parent / "data"

# URI scheme for our resources (avoids collision with file://, http://, etc.)
RESOURCE_URI_PREFIX = "personal-insights://"

# Create server first so we can register handlers with @server.list_resources() etc.
server = Server("personal-insights-mcp")


@server.list_resources()
async def list_resources() -> list[types.Resource]:
    """Return the list of resources this server exposes (food log, mood log)."""
    # HINT: Return [
    #     types.Resource(uri="personal-insights://food_log", name="food_log", description="..."),
    #     types.Resource(uri="personal-insights://mood_log", name="mood_log", description="..."),
    # ]
    raise NotImplementedError("TODO: return list of types.Resource for food_log and mood_log")


@server.read_resource()
async def read_resource(uri: types.AnyUrl) -> list[ReadResourceContents]:
    """Return the contents of the resource at the given URI."""
    # HINT: Parse uri (e.g. str(uri)) to see if it's personal-insights://food_log or mood_log.
    #       Map to DATA_DIR / "food_log.json" or DATA_DIR / "mood_log.json", read file, return
    #       [ReadResourceContents(content=file_text, mime_type="application/json")].
    #       If URI is unknown, raise ValueError or return 404-style handling.
    raise NotImplementedError("TODO: map URI to data file and return ReadResourceContents")


async def run_server(server: Server) -> None:
    logger.info("personal-insights-mcp server started")
    async with stdio_server() as streams:
        await server.run(streams[0], streams[1], server.create_initialization_options())
    logger.info("server stopped")


if __name__ == "__main__":
    anyio.run(run_server, server)
