import pytest
from fastapi import HTTPException

from app.auth.api_key import resolve_team_from_api_key
from app.models.schemas import Team


def test_valid_hr_key():
    ctx = resolve_team_from_api_key("test-hr-key")
    assert ctx.team == Team.HR


def test_invalid_key():
    with pytest.raises(HTTPException) as exc:
        resolve_team_from_api_key("bad-key")
    assert exc.value.status_code == 401