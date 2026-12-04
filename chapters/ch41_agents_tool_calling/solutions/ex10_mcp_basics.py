"""
Exercise 10 — A Minimal MCP-Style Tool Server and Client             [Tier: ◆ Extended]
Chapter 41 · Pattern: JSON-RPC 2.0 request/response over a line transport · Target time: 35 min

Problem
-------
The Model Context Protocol (MCP) standardises how an AI application (the *host*, through an MCP
*client*) discovers and calls tools offered by an MCP *server*. Messages are JSON-RPC 2.0. This
exercise builds a simplified, in-process model of the tools part, one JSON message per line
(as on a stdio transport):

- request:      ``{"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}``
- notification: no ``id``; the receiver sends **no** response.
- response:     ``{"jsonrpc": "2.0", "id": 1, "result": {...}}`` or ``... "error": {"code", "message"}}``

``MiniMCPServer`` handles:

- ``initialize`` -> ``{"protocolVersion", "capabilities": {"tools": {}}, "serverInfo": {name, version}}``
- ``notifications/initialized`` (notification) -> nothing
- ``tools/list`` -> ``{"tools": [{"name", "description", "inputSchema"}]}`` (sorted by name)
- ``tools/call`` with ``{"name", "arguments"}`` -> ``{"content": [{"type": "text", "text": ...}],
  "isError": bool}``. Argument-validation failures and tool exceptions are *results* with
  ``isError: true``, so the model can read them and retry.
- JSON-RPC errors: -32700 parse error, -32600 invalid request, -32601 method not found,
  -32602 invalid params (here: missing ``name`` or an unknown tool). ``tools/*`` before
  ``initialize`` is an invalid request in this exercise.

``MiniMCPClient(transport)`` (``transport`` sends a line, returns the reply line or ``None``)
offers ``initialize()``, ``list_tools()`` and ``call_tool(name, arguments)``; it assigns
increasing ids, checks the reply id and raises ``MCPError(code, message)`` on an error reply.

Examples
--------
>>> server = MiniMCPServer("demo", "0.1")
>>> server.handle('{"jsonrpc": "2.0", "method": "notifications/initialized"}') is None
True

Constraints
-----------
- Reuses Exercise 02: tool ``inputSchema`` = the generated ``parameters`` schema.
- This is a teaching model of the protocol, not a complete implementation: real MCP also has
  resources, prompts, capability negotiation details, cancellation and progress.

Approach ladder
---------------
1. Brute force — every application imports every tool's Python code: N apps x M tools
   integrations, one per language and framework.
2. Improved   — a private HTTP API per tool service: works, but each needs its own discovery,
   schema and error conventions.
3. Optimal    — one protocol for discovery (``tools/list``) and invocation (``tools/call``):
   any compliant client can use any compliant server; N + M implementations instead of N x M.

Hints
-----
- Dispatch with a dict ``{method: handler}``; unknown methods -> -32601.
- A request is invalid if it is not an object, ``jsonrpc != "2.0"`` or ``method`` is not a string.

Follow-ups
----------
- Security: a server's tool descriptions and results are untrusted text that reaches the model
  (prompt injection, → §42.11); review servers and scope their credentials.
- Which errors should be protocol errors and which tool results? Check the spec revision you
  target; this exercise follows the split described above.
"""
from __future__ import annotations

import json
from typing import Callable

from ex02_tool_schema import ToolError, ToolNotFound, ToolRegistry

PROTOCOL_VERSION = "2025-06-18"  # MCP revisions are date strings; use the one you negotiate
PARSE_ERROR, INVALID_REQUEST, METHOD_NOT_FOUND, INVALID_PARAMS = -32700, -32600, -32601, -32602


class MCPError(Exception):
    def __init__(self, code: int, message: str) -> None:
        super().__init__(f"{code}: {message}")
        self.code, self.message = code, message


class MiniMCPServer:
    def __init__(self, name: str, version: str) -> None:
        self.info = {"name": name, "version": version}
        self.registry = ToolRegistry()
        self.initialized = False
        self._methods: dict[str, Callable[[dict], dict]] = {
            "initialize": self._initialize, "tools/list": self._list, "tools/call": self._call}

    def tool(self, fn: Callable) -> Callable:
        return self.registry.register(fn)

    def _initialize(self, params: dict) -> dict:
        self.initialized = True
        return {"protocolVersion": PROTOCOL_VERSION, "capabilities": {"tools": {}},
                "serverInfo": self.info}

    def _list(self, params: dict) -> dict:
        return {"tools": [{"name": s["name"], "description": s["description"],
                           "inputSchema": s["parameters"]} for s in self.registry.schemas()]}

    def _call(self, params: dict) -> dict:
        name = params.get("name")
        if not isinstance(name, str):
            raise MCPError(INVALID_PARAMS, "tools/call needs a string 'name'")
        try:
            result = self.registry.call(name, params.get("arguments", {}))
        except ToolNotFound as exc:
            raise MCPError(INVALID_PARAMS, str(exc)) from None
        except ToolError as exc:  # bad arguments: a result the model can read and fix
            return {"content": [{"type": "text", "text": str(exc)}], "isError": True}
        except Exception as exc:  # noqa: BLE001 - tool failure, reported as a result
            return {"content": [{"type": "text", "text": f"{type(exc).__name__}: {exc}"}], "isError": True}
        return {"content": [{"type": "text", "text": json.dumps(result, sort_keys=True)}], "isError": False}

    def handle(self, line: str) -> str | None:
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            return self._error(None, PARSE_ERROR, "parse error")
        if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str):
            return self._error(msg.get("id") if isinstance(msg, dict) else None, INVALID_REQUEST, "invalid request")
        method, params = msg["method"], msg.get("params") or {}
        if "id" not in msg:  # notification: never answered, even when unknown
            return None
        req_id = msg["id"]
        if method not in self._methods:
            return self._error(req_id, METHOD_NOT_FOUND, f"method not found: {method}")
        if method != "initialize" and not self.initialized:
            return self._error(req_id, INVALID_REQUEST, "server not initialized")
        try:
            result = self._methods[method](params)
        except MCPError as exc:
            return self._error(req_id, exc.code, exc.message)
        return json.dumps({"jsonrpc": "2.0", "id": req_id, "result": result}, sort_keys=True)

    @staticmethod
    def _error(req_id, code: int, message: str) -> str:
        return json.dumps({"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}},
                          sort_keys=True)


class MiniMCPClient:
    def __init__(self, transport: Callable[[str], str | None]) -> None:
        self.transport, self.next_id, self.server_info = transport, 1, None

    def _request(self, method: str, params: dict) -> dict:
        req_id, self.next_id = self.next_id, self.next_id + 1
        reply = json.loads(self.transport(json.dumps(
            {"jsonrpc": "2.0", "id": req_id, "method": method, "params": params})))
        if reply.get("id") != req_id:
            raise MCPError(INVALID_REQUEST, f"reply id {reply.get('id')} != request id {req_id}")
        if "error" in reply:
            raise MCPError(reply["error"]["code"], reply["error"]["message"])
        return reply["result"]

    def initialize(self) -> dict:
        result = self._request("initialize", {"protocolVersion": PROTOCOL_VERSION, "capabilities": {},
                                              "clientInfo": {"name": "mini-client", "version": "0.1"}})
        self.server_info = result["serverInfo"]
        self.transport(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}))
        return result

    def list_tools(self) -> list[dict]:
        return self._request("tools/list", {})["tools"]

    def call_tool(self, name: str, arguments: dict) -> tuple[bool, str]:
        result = self._request("tools/call", {"name": name, "arguments": arguments})
        return (not result["isError"], "".join(c["text"] for c in result["content"] if c["type"] == "text"))


def build_server() -> MiniMCPServer:
    server = MiniMCPServer("notes-server", "0.1")
    notes = {"standup": "Ship the retry fix; review MCP PR."}

    @server.tool
    def read_note(title: str) -> str:
        """Read a note by title.

        Args:
            title: Exact note title.
        """
        if title not in notes:
            raise KeyError(f"no note {title!r}")
        return notes[title]

    @server.tool
    def list_notes() -> list:
        """List note titles."""
        return sorted(notes)

    return server


def main() -> None:
    server = build_server()
    wire: list[str] = []

    def transport(line: str) -> str | None:  # in-process stand-in for a stdio pipe
        wire.append(f"-> {line}")
        reply = server.handle(line)
        wire.append(f"<- {reply}")
        return reply

    print("== before initialize")
    print("  ", server.handle('{"jsonrpc": "2.0", "id": 0, "method": "tools/list"}'))
    client = MiniMCPClient(transport)
    print("== initialize:", client.initialize())
    print("== tools/list")
    for t in client.list_tools():
        print(f"   {t['name']}: {t['description']} inputSchema={json.dumps(t['inputSchema'], sort_keys=True)}")
    print("== tools/call")
    for name, args in [("list_notes", {}), ("read_note", {"title": "standup"}),
                       ("read_note", {"title": "lunch"}), ("read_note", {"name": "standup"})]:
        print(f"   {name}({args}) -> (ok, text)={client.call_tool(name, args)}")
    try:
        client.call_tool("delete_note", {})
    except MCPError as exc:
        print(f"   delete_note -> MCPError {exc}")
    print("== protocol errors")
    for line in ['{not json', '{"id": 9, "method": "tools/list"}',
                 '{"jsonrpc": "2.0", "id": 10, "method": "resources/list"}',
                 '{"jsonrpc": "2.0", "method": "notifications/unknown"}']:
        print(f"   {line[:52]:52} -> {server.handle(line)}")
    print("== first three wire lines")
    for w in wire[:3]:
        print("  ", w[:110])


if __name__ == "__main__":
    main()
