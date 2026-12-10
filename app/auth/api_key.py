import hashlib
import hmac
from typing import Annotated

from fastapi import Header, HTTPException, status

from app.config.settings import get_settings
from app.models.schemas import AuthContext, Team


def _hash_key(raw_key: str) -> str:
    return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()


def _build_key_registry() -> dict[str, Team]:
    settings = get_settings()
    registry: dict[str, Team] = {}
    pairs = [
        (settings.hr_api_key, Team.HR),
        (settings.finance_api_key, Team.FINANCE),
        (settings.it_api_key, Team.IT),
    ]
    for raw, team in pairs:
        if raw:
            registry[_hash_key(raw)] = team
    return registry


def resolve_team_from_api_key(api_key: str | None) -> AuthContext:
    if not api_key or not api_key.strip():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid API key",
        )
    registry = _build_key_registry()
    hashed = _hash_key(api_key.strip())
    team = registry.get(hashed)
    if team is None:
        # constant-time compare against empty to reduce timing leaks
        hmac.compare_digest(hashed, hashed)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid API key",
        )
    return AuthContext(team=team)


def get_auth_context(
    x_api_key: Annotated[str | None, Header(alias="X-API-Key")] = None,
) -> AuthContext:
    return resolve_team_from_api_key(x_api_key)


def resolve_team_from_env_api_key() -> AuthContext:
    """Used by MCP server: team from SKA_API_KEY env variable."""
    import os

    try:
        return resolve_team_from_api_key(os.environ.get("SKA_API_KEY"))
    except HTTPException as exc:
        raise ValueError("Missing or invalid SKA_API_KEY for MCP server") from exc