#!/usr/bin/env python3
"""Minimal MCP stdio server with bounded, typed local tools."""
import json
import sys
from sonar import SonarError, inspect, index, status, analyze, audio

REPO = {"type": "object", "properties": {"repo": {"type": "string", "description": "Explicit path inside the active Git repository"}}, "required": ["repo"], "additionalProperties": False}
EVENTS = {"type": "object", "properties": {"repo": {"type": "string"}, "call_id": {"type": "string"}, "events": {"type": "array", "maxItems": 500, "items": {"type": "object", "properties": {"call_id": {"type": "string"}, "stage": {"type": "string", "enum": ["scheduler", "telephony", "media", "asr", "inference", "tts", "post_call"]}, "outcome": {"type": "string", "enum": ["ok", "failed", "missing"]}, "timestamp": {"type": "string"}, "evidence_id": {"type": "string"}}, "required": ["call_id", "stage", "outcome", "evidence_id"]}}}, "required": ["repo", "call_id", "events"], "additionalProperties": False}
AUDIO = {"type": "object", "properties": {"file": {"type": "string"}, "authorized": {"type": "boolean"}}, "required": ["file", "authorized"], "additionalProperties": False}
TOOLS = {
    "sonar_inspect_repo": ("Inspect bounded source references and Git identity without storing source text.", REPO, lambda a: inspect(a["repo"])),
    "sonar_detect_voice_stack": ("Detect candidate voice technologies with exact file and line references.", REPO, lambda a: inspect(a["repo"])),
    "sonar_index_evidence": ("Explicitly save local source hashes and references outside the host repository.", REPO, lambda a: index(a["repo"])),
    "sonar_repo_status": ("Check local index existence and staleness against current files.", REPO, lambda a: status(a["repo"])),
    "sonar_analyze_call": ("Reconstruct one call from explicitly supplied normalized metadata events.", EVENTS, lambda a: analyze(a["repo"], a["events"], a["call_id"])),
    "sonar_diagnose_failure": ("Return a conservative stage-level candidate or request missing proof.", EVENTS, lambda a: analyze(a["repo"], a["events"], a["call_id"])),
    "sonar_analyze_audio": ("Compute local PCM WAV signal statistics for an explicitly authorized recording.", AUDIO, lambda a: audio(a["file"], a["authorized"])),
}


def response(request):
    method = request.get("method")
    if method == "initialize":
        return {"protocolVersion": "2025-06-18", "capabilities": {"tools": {"listChanged": False}}, "serverInfo": {"name": "kausen-sonar", "version": "0.1.1"}}
    if method == "ping": return {}
    if method == "tools/list":
        return {"tools": [{"name": n, "description": desc, "inputSchema": schema} for n, (desc, schema, _) in TOOLS.items()]}
    if method == "tools/call":
        params = request.get("params") or {}
        if not isinstance(params, dict): raise SonarError("INVALID_ARGUMENTS", "params must be an object")
        name, args = params.get("name"), params.get("arguments") or {}
        if name not in TOOLS: raise SonarError("UNKNOWN_TOOL", "Tool is not implemented")
        _, schema, fn = TOOLS[name]
        if not isinstance(args, dict) or any(k not in schema["properties"] for k in args) or any(k not in args for k in schema["required"]):
            raise SonarError("INVALID_ARGUMENTS", "Arguments do not match tool schema")
        result = fn(args)
        return {"content": [{"type": "text", "text": json.dumps(result, separators=(",", ":"))}], "structuredContent": result, "isError": False}
    raise SonarError("METHOD_NOT_FOUND", "Unsupported MCP method")


def main():
    for line in sys.stdin:
        try:
            request = json.loads(line)
            if not isinstance(request, dict): continue
            if "id" not in request: continue
            try:
                result = response(request)
                reply = {"jsonrpc": "2.0", "id": request["id"], "result": result}
            except (SonarError, KeyError, OSError, ValueError, TypeError, AttributeError) as exc:
                code = getattr(exc, "code", "INPUT_ERROR")
                if request.get("method") == "tools/call":
                    error = {"error": code, "message": str(exc)}
                    reply = {"jsonrpc": "2.0", "id": request["id"], "result": {"content": [{"type": "text", "text": json.dumps(error)}], "structuredContent": error, "isError": True}}
                else:
                    reply = {"jsonrpc": "2.0", "id": request["id"], "error": {"code": -32601 if code == "METHOD_NOT_FOUND" else -32602, "message": str(exc)}}
            except Exception:
                reply = {"jsonrpc": "2.0", "id": request["id"], "error": {"code": -32603, "message": "Internal server error"}}
            print(json.dumps(reply, separators=(",", ":")), flush=True)
        except (json.JSONDecodeError, UnicodeError):
            print(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}), flush=True)


if __name__ == "__main__": main()
