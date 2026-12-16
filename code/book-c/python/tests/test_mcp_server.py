"""Calls the MCP server in-process through the SDK's Client (MCP Python SDK v2)."""

import json

import pytest

pytest.importorskip("mcp")

from mcp import Client  # noqa: E402

from mcp_server.banking_server import mcp  # noqa: E402


def payload(result):
    if getattr(result, "structured_content", None):
        return result.structured_content
    return json.loads(result.content[0].text)


async def test_lists_tools():
    async with Client(mcp) as client:
        tools = {t.name for t in (await client.list_tools()).tools}
    assert {"get_account_balance", "initiate_transfer"} <= tools


async def test_transfer_goes_through_policy():
    # The demo caller is a retail customer: 5,000 GBP single-payment limit in the UK example.
    async with Client(mcp) as client:
        small = payload(await client.call_tool("initiate_transfer",
                                               {"from_account": "A", "to_account": "ACC-SAVINGS-1", "amount": 20}))
        big = payload(await client.call_tool("initiate_transfer",
                                             {"from_account": "A", "to_account": "ACC-SAVINGS-1", "amount": 9000}))
    assert small["status"] == "submitted"
    assert big["status"] == "refused"  # over the retail single-payment limit
