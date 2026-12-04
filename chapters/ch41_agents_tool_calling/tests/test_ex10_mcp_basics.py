import json

import pytest


def rpc(server, method, params=None, req_id=1):
    msg = {"jsonrpc": "2.0", "id": req_id, "method": method}
    if params is not None:
        msg["params"] = params
    return json.loads(server.handle(json.dumps(msg)))


def ready_server(m):
    server = m.build_server()
    rpc(server, "initialize", {})
    return server


def test_examples(load):
    m = load("ex10_mcp_basics")
    server = m.MiniMCPServer("demo", "0.1")
    assert server.handle('{"jsonrpc": "2.0", "method": "notifications/initialized"}') is None


def test_initialize_and_list(load):
    m = load("ex10_mcp_basics")
    server = m.build_server()
    init = rpc(server, "initialize", {"protocolVersion": m.PROTOCOL_VERSION})
    assert init["id"] == 1 and init["result"]["capabilities"] == {"tools": {}}
    assert init["result"]["serverInfo"] == {"name": "notes-server", "version": "0.1"}
    tools = rpc(server, "tools/list", req_id=2)["result"]["tools"]
    assert [t["name"] for t in tools] == ["list_notes", "read_note"]
    assert tools[1]["inputSchema"]["required"] == ["title"]
    assert set(tools[1]) == {"name", "description", "inputSchema"}


def test_tools_before_initialize_rejected(load):
    m = load("ex10_mcp_basics")
    reply = rpc(m.build_server(), "tools/list")
    assert reply["error"]["code"] == m.INVALID_REQUEST and reply["id"] == 1


def test_tool_results_and_tool_errors(load):
    m = load("ex10_mcp_basics")
    server = ready_server(m)
    ok = rpc(server, "tools/call", {"name": "read_note", "arguments": {"title": "standup"}})["result"]
    assert ok["isError"] is False and ok["content"][0]["type"] == "text"
    assert json.loads(ok["content"][0]["text"]).startswith("Ship")
    for args in ({"title": "lunch"}, {"name": "x"}, {"title": 3}):
        res = rpc(server, "tools/call", {"name": "read_note", "arguments": args})["result"]
        assert res["isError"] is True          # a result the model can read, not a protocol error


@pytest.mark.parametrize("line, code", [
    ("{not json", -32700),
    ('[1, 2]', -32600),
    ('{"id": 4, "method": "tools/list"}', -32600),
    ('{"jsonrpc": "2.0", "id": 4, "method": 7}', -32600),
    ('{"jsonrpc": "2.0", "id": 4, "method": "resources/list"}', -32601),
    ('{"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "rm"}}', -32602),
    ('{"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {}}', -32602),
])
def test_protocol_errors(load, line, code):
    m = load("ex10_mcp_basics")
    reply = json.loads(ready_server(m).handle(line))
    assert reply["jsonrpc"] == "2.0" and reply["error"]["code"] == code and "result" not in reply


def test_notifications_never_answered(load):
    m = load("ex10_mcp_basics")
    server = ready_server(m)
    assert server.handle('{"jsonrpc": "2.0", "method": "tools/list"}') is None
    assert server.handle('{"jsonrpc": "2.0", "method": "no/such"}') is None


def test_client_round_trip(load):
    m = load("ex10_mcp_basics")
    server, sent = m.build_server(), []

    def transport(line):
        sent.append(json.loads(line))
        return server.handle(line)

    client = m.MiniMCPClient(transport)
    client.initialize()
    assert client.server_info["name"] == "notes-server"
    assert sent[1] == {"jsonrpc": "2.0", "method": "notifications/initialized"}
    assert [t["name"] for t in client.list_tools()] == ["list_notes", "read_note"]
    assert client.call_tool("list_notes", {}) == (True, '["standup"]')
    assert client.call_tool("read_note", {"title": "nope"})[0] is False
    with pytest.raises(m.MCPError) as info:
        client.call_tool("delete_note", {})
    assert info.value.code == m.INVALID_PARAMS
    ids = [s["id"] for s in sent if "id" in s]
    assert ids == sorted(set(ids))              # increasing, unique request ids


def test_client_rejects_mismatched_reply_id(load):
    m = load("ex10_mcp_basics")
    client = m.MiniMCPClient(lambda line: '{"jsonrpc": "2.0", "id": 99, "result": {}}')
    with pytest.raises(m.MCPError, match="reply id"):
        client.list_tools()
