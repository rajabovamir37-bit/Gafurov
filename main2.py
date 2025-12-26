from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from jose import jwt

app = FastAPI(title="API спортивных соревнований")

# ======================
# JWT (упрощённо)
# ======================
SECRET_KEY = "SECRET"
ALGORITHM = "HS256"

def create_token(role: str):
    return jwt.encode({"role": role}, SECRET_KEY, algorithm=ALGORITHM)

def get_role(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload.get("role")
    except:
        raise HTTPException(status_code=401, detail="Invalid token")

# ======================
# МОДЕЛИ ДАННЫХ
# ======================
class Team(BaseModel):
    id: int
    name: str
    city: str
    coach: str
    founded_year: int

class Player(BaseModel):
    id: int
    first_name: str
    last_name: str
    position: str
    number: int
    team_id: int

class Match(BaseModel):
    id: int
    home_team_id: int
    away_team_id: int
    date: datetime
    place: str
    status: str = "запланирован"
    home_score: int = 0
    away_score: int = 0

# ======================
# ХРАНИЛИЩА (in-memory)
# ======================
teams: List[Team] = []
players: List[Player] = []
matches: List[Match] = []

# ======================
# КОМАНДЫ
# ======================
@app.post("/api/teams", response_model=Team)
def create_team(team: Team):
    teams.append(team)
    return team

@app.get("/api/teams", response_model=List[Team])
def get_teams():
    return teams

@app.get("/api/teams/{team_id}")
def get_team(team_id: int):
    for team in teams:
        if team.id == team_id:
            return team
    raise HTTPException(404, "Team not found")

@app.delete("/api/teams/{team_id}")
def delete_team(team_id: int):
    global teams
    teams = [t for t in teams if t.id != team_id]
    return {"message": "Team deleted"}

# ======================
# ИГРОКИ
# ======================
@app.post("/api/players", response_model=Player)
def create_player(player: Player):
    players.append(player)
    return player

@app.get("/api/players", response_model=List[Player])
def get_players():
    return players

@app.get("/api/teams/{team_id}/players", response_model=List[Player])
def get_team_players(team_id: int):
    return [p for p in players if p.team_id == team_id]

# ======================
# МАТЧИ
# ======================
@app.post("/api/matches", response_model=Match)
def create_match(match: Match):
    matches.append(match)
    return match

@app.get("/api/matches", response_model=List[Match])
def get_matches(
    status: Optional[str] = None
):
    if status:
        return [m for m in matches if m.status == status]
    return matches

@app.patch("/api/matches/{match_id}/score")
def update_score(
    match_id: int,
    home_score: int,
    away_score: int,
    token: str
):
    role = get_role(token)
    if role not in ["editor", "admin"]:
        raise HTTPException(403, "No permission")

    for match in matches:
        if match.id == match_id:
            match.home_score = home_score
            match.away_score = away_score
            match.status = "в процессе"
            return match

    raise HTTPException(404, "Match not found")

# ======================
# АВТОРИЗАЦИЯ (пример)
# ======================
@app.get("/api/token")
def login(role: str):
    """
    role: viewer | editor | admin
    """
    return {"token": create_token(role)}
