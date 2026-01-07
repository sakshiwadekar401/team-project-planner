import json
import os
from datetime import datetime
from team_base import TeamBase

DB_FILE = "db/teams.json"


class TeamService(TeamBase):

    def _load_teams(self):
        if not os.path.exists(DB_FILE):
            return []
        with open(DB_FILE, "r") as f:
            return json.load(f)

    def _save_teams(self, teams):
        with open(DB_FILE, "w") as f:
            json.dump(teams, f, indent=2)

    def create_team(self, request: str) -> str:
        data = json.loads(request)

        name = data.get("name")
        description = data.get("description")
        admin = data.get("admin")

        if not name or not description or not admin:
            raise Exception("name, description and admin required")

        if len(name) > 64:
            raise Exception("team name too long")

        if len(description) > 128:
            raise Exception("description too long")

        teams = self._load_teams()

        # team names must be unique
        for team in teams:
            if team["name"] == name:
                raise Exception("team already exists")

        new_team = {
            "id": len(teams) + 1,
            "name": name,
            "description": description,
            "admin": admin,
            "users": [admin],
            "creation_time": datetime.now().isoformat()
        }

        teams.append(new_team)
        self._save_teams(teams)

        return json.dumps({"id": new_team["id"]})


    def list_teams(self) -> str:
        teams = self._load_teams()
        result = []

        for team in teams:
            result.append({
                "name": team["name"],
                "description": team["description"],
                "creation_time": team["creation_time"],
                "admin": team["admin"]
            })

        return json.dumps(result)

    def describe_team(self, request: str) -> str:
        data = json.loads(request)
        team_id = data.get("id")

        if not team_id:
            raise Exception("team id required")

        teams = self._load_teams()

        for team in teams:
            if team["id"] == team_id:
                return json.dumps({
                    "name": team["name"],
                    "description": team["description"],
                    "creation_time": team["creation_time"],
                    "admin": team["admin"]
                })

        raise Exception("team not found")

    def update_team(self, request: str) -> str:
        data = json.loads(request)
        team_id = data.get("id")
        team_data = data.get("team")

        if not team_id or not team_data:
            raise Exception("invalid request")

        teams = self._load_teams()

        team_to_update = None
        for team in teams:
            if team["id"] == team_id:
                team_to_update = team
                break

        if not team_to_update:
            raise Exception("team not found")

        new_name = team_data.get("name", team_to_update["name"])
        new_description = team_data.get("description", team_to_update["description"])
        new_admin = team_data.get("admin", team_to_update["admin"])

        if len(new_name) > 64:
            raise Exception("team name too long")

        if len(new_description) > 128:
            raise Exception("description too long")

        # team name must remain unique
        for team in teams:
            if team["id"] != team_id and team["name"] == new_name:
                raise Exception("team name already exists")

        team_to_update["name"] = new_name
        team_to_update["description"] = new_description
        team_to_update["admin"] = new_admin

        self._save_teams(teams)
        return json.dumps({"status": "updated"})

    def add_users_to_team(self, request: str) -> str:
        data = json.loads(request)
        team_id = data.get("id")
        users = data.get("users")

        if not team_id or not users:
            raise Exception("team id and users required")

        teams = self._load_teams()

        for team in teams:
            if team["id"] == team_id:
                existing_users = team["users"]

                for user_id in users:
                    if user_id not in existing_users:
                        existing_users.append(user_id)

                if len(existing_users) > 50:
                    raise Exception("team user limit exceeded")

                team["users"] = existing_users
                self._save_teams(teams)
                return json.dumps({"status": "updated"})

        raise Exception("team not found")

    def remove_users_from_team(self, request: str) -> str:
        data = json.loads(request)
        team_id = data.get("id")
        users = data.get("users")

        if not team_id or not users:
            raise Exception("team id and users required")

        teams = self._load_teams()

        for team in teams:
            if team["id"] == team_id:
                existing_users = team["users"]

                for user_id in users:
                    if user_id == team["admin"]:
                        raise Exception("cannot remove team admin")

                    if user_id in existing_users:
                        existing_users.remove(user_id)

                team["users"] = existing_users
                self._save_teams(teams)
                return json.dumps({"status": "updated"})

        raise Exception("team not found")
    
    def list_team_users(self, request: str) -> str:
        data = json.loads(request)
        team_id = data.get("id")

        if not team_id:
            raise Exception("team id required")

        teams = self._load_teams()

        team = None
        for t in teams:
            if t["id"] == team_id:
                team = t
                break

        if not team:
            raise Exception("team not found")

        users_file = "db/users.json"
        if not os.path.exists(users_file):
            return json.dumps([])

        with open(users_file, "r") as f:
            all_users = json.load(f)

        result = []
        for user in all_users:
            if user["id"] in team["users"]:
                result.append({
                    "id": user["id"],
                    "name": user["name"],
                    "display_name": user["display_name"]
                })

        return json.dumps(result)
