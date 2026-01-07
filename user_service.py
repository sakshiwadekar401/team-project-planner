import json
import os
from datetime import datetime
from user_base import UserBase

DB_FILE = "db/users.json"


class UserService(UserBase):

    def _load_users(self):
        if not os.path.exists(DB_FILE):
            return []
        with open(DB_FILE, "r") as f:
            return json.load(f)

    def _save_users(self, users):
        with open(DB_FILE, "w") as f:
            json.dump(users, f, indent=2)

    def create_user(self, request: str) -> str:
        data = json.loads(request)

        name = data.get("name")
        display_name = data.get("display_name")

        if not name or not display_name:
            raise Exception("name and display_name required")

        if len(name) > 64 or len(display_name) > 64:
            raise Exception("name or display_name too long")

        users = self._load_users()

        # usernames must be unique
        for user in users:
            if user["name"] == name:
                raise Exception("user already exists")

        new_user = {
            "id": len(users) + 1,
            "name": name,
            "display_name": display_name,
            "creation_time": datetime.now().isoformat()
        }

        users.append(new_user)
        self._save_users(users)

        return json.dumps({"id": new_user["id"]})

    def list_users(self) -> str:
        users = self._load_users()
        result = []

        for user in users:
            result.append({
                "name": user["name"],
                "display_name": user["display_name"],
                "creation_time": user["creation_time"]
            })

        return json.dumps(result)

    def describe_user(self, request: str) -> str:
        data = json.loads(request)
        user_id = data.get("id")

        if not user_id:
            raise Exception("id required")

        users = self._load_users()

        for user in users:
            if user["id"] == user_id:
                return json.dumps({
                    "name": user["name"],
                    "display_name": user["display_name"],
                    "creation_time": user["creation_time"]
                })

        raise Exception("user not found")

    def update_user(self, request: str) -> str:
        data = json.loads(request)
        user_id = data.get("id")
        user_data = data.get("user")

        if not user_id or not user_data:
            raise Exception("invalid request")

        # username should not be changed
        if "name" in user_data:
            raise Exception("name cannot be updated")

        if "display_name" in user_data and len(user_data["display_name"]) > 128:
            raise Exception("display_name too long")

        users = self._load_users()

        for user in users:
            if user["id"] == user_id:
                if "display_name" in user_data:
                    user["display_name"] = user_data["display_name"]
                self._save_users(users)
                return json.dumps({"status": "updated"})

        raise Exception("user not found")

    def get_user_teams(self, request: str) -> str:
        data = json.loads(request)
        user_id = data.get("id")

        if not user_id:
            raise Exception("user id required")

        teams_file = "db/teams.json"
        if not os.path.exists(teams_file):
            return json.dumps([])

        with open(teams_file, "r") as f:
            teams = json.load(f)

        result = []

        for team in teams:
            if user_id in team.get("users", []):
                result.append({
                    "name": team["name"],
                    "description": team["description"],
                    "creation_time": team["creation_time"]
                })

        return json.dumps(result)

