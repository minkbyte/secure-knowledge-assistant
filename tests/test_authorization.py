from app.auth.authorization import allowed_teams_for, team_can_access_document
from app.models.schemas import Team


def test_hr_can_access_public():
    assert team_can_access_document(Team.HR, "PUBLIC")
    assert team_can_access_document(Team.HR, "HR")
    assert not team_can_access_document(Team.HR, "Finance")


def test_allowed_teams_filter():
    teams = allowed_teams_for(Team.FINANCE)
    assert "Finance" in teams
    assert "PUBLIC" in teams
    assert "HR" not in teams