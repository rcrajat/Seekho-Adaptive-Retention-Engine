"""
Email service that connects to the custom MCP Email Server.

Uses MCP client SDK to spawn the MCP server as a subprocess
and call its tools (send_review_email, send_session_summary_email).
This demonstrates proper MCP client-server architecture.
"""

import os
import sys
import asyncio
import json
from contextlib import asynccontextmanager

# MCP client imports
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Path to our MCP server
MCP_SERVER_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "mcp_email_server.py")
PYTHON_PATH = sys.executable  # Use same Python interpreter

APP_URL = os.getenv("APP_URL", "http://localhost:5173")


async def _call_mcp_tool(tool_name: str, arguments: dict) -> str:
    """Connect to MCP email server and call a tool."""
    server_params = StdioServerParameters(
        command=PYTHON_PATH,
        args=[MCP_SERVER_PATH],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # Call the tool
            result = await session.call_tool(tool_name, arguments)

            # Extract text from result
            if result.content:
                for block in result.content:
                    if hasattr(block, "text"):
                        return block.text
            return "No response from MCP server"


def _run_async(coro):
    """Run an async coroutine from sync code safely."""
    try:
        loop = asyncio.get_running_loop()
        # We're inside an event loop (uvicorn) — run in a new thread
        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor() as pool:
            future = pool.submit(asyncio.run, coro)
            return future.result(timeout=30)
    except RuntimeError:
        # No event loop running — safe to use asyncio.run
        return asyncio.run(coro)


def send_review_notification(
    learner_name: str,
    concept_name: str,
    challenge_question: str,
    intervention_id: int,
    video_title: str,
) -> str:
    """Send a review notification email via MCP server."""
    review_url = f"{APP_URL}/review/{intervention_id}"

    try:
        result = _run_async(
            _call_mcp_tool("send_review_email", {
                "learner_name": learner_name,
                "concept_name": concept_name,
                "challenge_question": challenge_question,
                "review_url": review_url,
                "video_title": video_title,
            })
        )
        print(f"[MCP Email] {result}")
        return result
    except Exception as e:
        error_msg = f"[MCP Email] Failed to send: {e}"
        print(error_msg)
        return error_msg


def send_session_summary(
    learner_name: str,
    video_title: str,
    concept_scores: dict,
    overall_mastery: float,
) -> str:
    """Send a session summary email via MCP server."""
    # Build summary text from concept scores
    lines = []
    for name, data in concept_scores.items():
        score_pct = int(data.get("mastery_score", 0) * 100)
        bloom = data.get("bloom_level", "remember")
        lines.append(f"  • {name}: {score_pct}% ({bloom})")

    concepts_summary = "\n".join(lines) if lines else "No concepts scored."

    dashboard_url = f"{APP_URL}/dashboard"

    try:
        result = _run_async(
            _call_mcp_tool("send_session_summary_email", {
                "learner_name": learner_name,
                "video_title": video_title,
                "concepts_summary": concepts_summary,
                "overall_mastery": overall_mastery,
                "dashboard_url": dashboard_url,
            })
        )
        print(f"[MCP Email] {result}")
        return result
    except Exception as e:
        error_msg = f"[MCP Email] Failed to send summary: {e}"
        print(error_msg)
        return error_msg
