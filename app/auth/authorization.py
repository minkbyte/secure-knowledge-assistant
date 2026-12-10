from app.models.schemas import Team


PUBLIC_TEAM = Team.PUBLIC.value


def allowed_teams_for(auth_team: Team) -> list[str]:
    if auth_team == Team.PUBLIC:
        return [PUBLIC_TEAM]
    return [auth_team.value, PUBLIC_TEAM]


def team_can_access_document(auth_team: Team, document_team: str) -> bool:
    if document_team == PUBLIC_TEAM:
        return True
    return document_team == auth_team.value


def chroma_where_filter(auth_team: Team) -> dict:
    teams = allowed_teams_for(auth_team)
    if len(teams) == 1:
        return {"team": teams[0]}
    return {"team": {"$in": teams}}