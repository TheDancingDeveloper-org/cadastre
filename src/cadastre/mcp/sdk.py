"""Registration helpers for SDK-backed stdio MCP without business logic."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterable
from functools import wraps
from typing import Annotated, Any

from pydantic import Field

from cadastre.api.registry import ARGUMENT_DESCRIPTIONS as _DESCRIPTIONS
from cadastre.core.artifacts import artifact_kinds
from cadastre.core.errors import (
    AmbiguousEntityError,
    MissingEntityError,
    UnknownKindError,
    UsageError,
)

# The artifact kinds `check` accepts, as an annotation the SDK renders into the
# published schema. The set is closed, so saying so is what keeps a client from
# having to discover it by sending a wrong value and reading the error. Built
# from the parser registry, so a new parser cannot skip the schema.
ArtifactKind = Annotated[str, Field(json_schema_extra={"enum": list(artifact_kinds())})]

# Described arguments. The SDK renders the description into the published
# schema, so a client reads what a field is for before it calls — the same
# text the Streamable HTTP schema publishes (api.registry).
Intent = Annotated[str, Field(description=_DESCRIPTIONS["intent"])]
ArtifactPath = Annotated[str, Field(description=_DESCRIPTIONS["artifact"])]
EntityId = Annotated[str | None, Field(description=_DESCRIPTIONS["entity_id"])]
Query = Annotated[str | None, Field(description=_DESCRIPTIONS["query"])]
ServiceName = Annotated[str, Field(description=_DESCRIPTIONS["service"])]
Action = Annotated[str | None, Field(description=_DESCRIPTIONS["action"])]
Hostname = Annotated[str, Field(description=_DESCRIPTIONS["hostname"])]
ProductName = Annotated[str | None, Field(description=_DESCRIPTIONS["product"])]
HostRef = Annotated[str, Field(description=_DESCRIPTIONS["host"])]
SecretRef = Annotated[str, Field(description=_DESCRIPTIONS["ref"])]
FromContext = Annotated[str, Field(description=_DESCRIPTIONS["from_context"])]
Target = Annotated[str, Field(description=_DESCRIPTIONS["to"])]


def error_kind(exc: Exception) -> str:
    if isinstance(exc, UnknownKindError):
        return "unknown_kind"
    if isinstance(exc, MissingEntityError):
        return "missing_entity"
    if isinstance(exc, AmbiguousEntityError):
        return "ambiguous_entity"
    if isinstance(exc, (UsageError, OSError, ValueError, TypeError)):
        return "invalid_argument"
    if type(exc).__name__ == "CatalogError":
        return "catalog_error"
    return type(exc).__name__


def _registered(tool: Callable[..., str]) -> Callable[..., Any]:
    """Turn Cadastre's JSON string into an MCP error result when necessary."""

    @wraps(tool)
    def wrapped(*args: Any, **kwargs: Any) -> Any:
        rendered = tool(*args, **kwargs)
        try:
            payload = json.loads(rendered)
        except (TypeError, json.JSONDecodeError):
            return rendered
        error = payload.get("error") if isinstance(payload, dict) else None
        result = payload.get("result") if isinstance(payload, dict) else None
        if error is None and isinstance(result, dict):
            error = result.get("error")
        if not isinstance(error, dict):
            return rendered

        from mcp.types import CallToolResult, TextContent

        message = str(error.get("message", "tool failed"))
        return CallToolResult(
            content=[TextContent(type="text", text=message)],
            structured_content={"error": error},
            is_error=True,
        )

    return wrapped


def register(server: Any, tools: Iterable[Callable[..., str]]) -> None:
    for tool in tools:
        # The MCP SDK may infer an output schema from the wrapped function's
        # annotation.  Cadastre returns an already-serialized JSON document;
        # force the unstructured path so protocol-level error results retain
        # their structuredContent instead of being validated as `{result: ...}`.
        wrapped = _registered(tool)
        try:
            server.add_tool(wrapped, structured_output=False)
        except TypeError:  # Older optional SDKs do not expose this parameter.
            server.add_tool(wrapped)
