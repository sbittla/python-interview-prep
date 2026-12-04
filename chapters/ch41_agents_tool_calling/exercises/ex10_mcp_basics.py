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

Hints
-----
- Dispatch with a dict ``{method: handler}``; unknown methods -> -32601.
- A request is invalid if it is not an object, ``jsonrpc != "2.0"`` or ``method`` is not a string.

Wrong-but-tempting
------------------
- Answering notifications: the peer does not expect (or match) a reply.
- Reporting a tool's own failure as a protocol error: the client treats it as a fault and the
  model never reads the message.
- Not checking the reply id: replies to concurrent requests get swapped.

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
        raise NotImplementedError("TODO")

    def _list(self, params: dict) -> dict:
        raise NotImplementedError("TODO")

    def _call(self, params: dict) -> dict:
        raise NotImplementedError("TODO")

    def handle(self, line: str) -> str | None:
        raise NotImplementedError("TODO")

    @staticmethod
    def _error(req_id, code: int, message: str) -> str:
        return json.dumps({"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}},
                          sort_keys=True)


class MiniMCPClient:
    def __init__(self, transport: Callable[[str], str | None]) -> None:
        self.transport, self.next_id, self.server_info = transport, 1, None

    def _request(self, method: str, params: dict) -> dict:
        raise NotImplementedError("TODO")

    def initialize(self) -> dict:
        raise NotImplementedError("TODO")

    def list_tools(self) -> list[dict]:
        raise NotImplementedError("TODO")

    def call_tool(self, name: str, arguments: dict) -> tuple[bool, str]:
        raise NotImplementedError("TODO")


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
