import json
import os
from datetime import datetime
from project_board_base import ProjectBoardBase

BOARDS_FILE = "db/boards.json"
TASKS_FILE = "db/tasks.json"


class ProjectBoardService(ProjectBoardBase):

    def _load_boards(self):
        if not os.path.exists(BOARDS_FILE):
            return []
        with open(BOARDS_FILE, "r") as f:
            return json.load(f)

    def _save_boards(self, boards):
        with open(BOARDS_FILE, "w") as f:
            json.dump(boards, f, indent=2)

    def _load_tasks(self):
        if not os.path.exists(TASKS_FILE):
            return []
        with open(TASKS_FILE, "r") as f:
            return json.load(f)

    def _save_tasks(self, tasks):
        with open(TASKS_FILE, "w") as f:
            json.dump(tasks, f, indent=2)

    def create_board(self, request: str) -> str:
        data = json.loads(request)

        name = data.get("name")
        description = data.get("description")
        team_id = data.get("team_id")

        if not name or not description or not team_id:
            raise Exception("name, description and team_id required")

        if len(name) > 64:
            raise Exception("board name too long")

        if len(description) > 128:
            raise Exception("description too long")

        boards = self._load_boards()

        # board name must be unique within a team
        for board in boards:
            if board["name"] == name and board["team_id"] == team_id:
                raise Exception("board already exists for this team")

        new_board = {
            "id": len(boards) + 1,
            "name": name,
            "description": description,
            "team_id": team_id,
            "status": "OPEN",
            "creation_time": datetime.now().isoformat(),
            "end_time": None
        }

        boards.append(new_board)
        self._save_boards(boards)

        return json.dumps({"id": new_board["id"]})
    
    def list_boards(self, request: str) -> str:
        data = json.loads(request)
        team_id = data.get("id")

        if not team_id:
            raise Exception("team id required")

        boards = self._load_boards()
        result = []

        for board in boards:
            if board["team_id"] == team_id and board["status"] == "OPEN":
                result.append({
                    "id": board["id"],
                    "name": board["name"]
                })

        return json.dumps(result)

    def close_board(self, request: str) -> str:
        data = json.loads(request)
        board_id = data.get("id")

        if not board_id:
            raise Exception("board id required")

        boards = self._load_boards()
        tasks = self._load_tasks()

        board_found = False

        for board in boards:
            if board["id"] == board_id:
                board_found = True

                if board["status"] == "CLOSED":
                    raise Exception("board already closed")

                # all tasks for this board must be COMPLETE
                for task in tasks:
                    if task["board_id"] == board_id and task["status"] != "COMPLETE":
                        raise Exception("cannot close board with incomplete tasks")

                board["status"] = "CLOSED"
                board["end_time"] = datetime.now().isoformat()
                self._save_boards(boards)

                return json.dumps({"status": "closed"})

        if not board_found:
            raise Exception("board not found")
        
    def add_task(self, request: str) -> str:
        data = json.loads(request)

        title = data.get("title")
        description = data.get("description")
        user_id = data.get("user_id")
        board_id = data.get("board_id")

        if not title or not description or not user_id or not board_id:
            raise Exception("title, description, user_id and board_id required")

        if len(title) > 64:
            raise Exception("task title too long")

        if len(description) > 128:
            raise Exception("description too long")

        boards = self._load_boards()
        tasks = self._load_tasks()

        board_found = False
        for board in boards:
            if board["id"] == board_id:
                board_found = True
                if board["status"] != "OPEN":
                    raise Exception("cannot add task to closed board")
                break

        if not board_found:
            raise Exception("board not found")

        # task title must be unique within the board
        for task in tasks:
            if task["board_id"] == board_id and task["title"] == title:
                raise Exception("task already exists on this board")

        new_task = {
            "id": len(tasks) + 1,
            "board_id": board_id,
            "title": title,
            "description": description,
            "user_id": user_id,
            "status": "OPEN",
            "creation_time": datetime.now().isoformat()
        }

        tasks.append(new_task)
        self._save_tasks(tasks)

        return json.dumps({"id": new_task["id"]})

    def update_task_status(self, request: str) -> str:
        data = json.loads(request)

        task_id = data.get("id")
        status = data.get("status")

        if not task_id or not status:
            raise Exception("task id and status required")

        if status not in ["OPEN", "IN_PROGRESS", "COMPLETE"]:
            raise Exception("invalid task status")

        tasks = self._load_tasks()

        for task in tasks:
            if task["id"] == task_id:
                task["status"] = status
                self._save_tasks(tasks)
                return json.dumps({"status": "updated"})

        raise Exception("task not found")

    def export_board(self, request: str) -> str:
        data = json.loads(request)
        board_id = data.get("id")

        if not board_id:
            raise Exception("board id required")

        boards = self._load_boards()
        tasks = self._load_tasks()

        board = None
        for b in boards:
            if b["id"] == board_id:
                board = b
                break

        if not board:
            raise Exception("board not found")

        if not os.path.exists("out"):
            os.makedirs("out")

        file_name = f"board_{board_id}.txt"
        file_path = os.path.join("out", file_name)

        with open(file_path, "w") as f:
            f.write(f"Board: {board['name']}\n")
            f.write(f"Description: {board['description']}\n")
            f.write(f"Status: {board['status']}\n\n")
            f.write("Tasks:\n")

            has_tasks = False
            for task in tasks:
                if task["board_id"] == board_id:
                    has_tasks = True
                    f.write(
                        f"- {task['title']} "
                        f"[{task['status']}] "
                        f"(User: {task['user_id']})\n"
                    )

            if not has_tasks:
                f.write("No tasks found\n")

        return json.dumps({"out_file": file_name})
