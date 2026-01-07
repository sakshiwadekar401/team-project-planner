# Team Project Planner

Backend APIs for managing users, teams and project boards.

## Implementation

Extended the base classes to implement:
- UserService - handles users.
- TeamService - manages teams and members.
- BoardService - handles project boards and tasks.

All APIs take JSON as input and return JSON as output.

## Storage

JSON files are used for data storage in the `db/` folder (`users.json`, `teams.json`, `boards.json`).

This keeps the implementation simple, dependency-free, and easy to debug.

## Main Features

**Users:**
- Create accounts.
- Update display names.
- View the teams a user belongs to

**Teams:**
- Create teams with an admin.
- Add and remove members (maximum 50 users).
- Admin cannot be removed from the team.

**Boards:**
- Create boards per team.
- Add tasks to boards.
- Track task status.
- Close boards only when all tasks are completed.
- Export board details to a `.txt` file


## Validation & Errors

- Checks for required fields.
- Enforces length limits.
- Prevents duplicates (usernames, team names, task titles).
- Raises exceptions with clear error messages for invalid input.

## Assumptions

- Single-user system (no concurrency).
- Sequential ID generation.
- No delete functionality required.
- Once a board is closed, it stays closed.

The implementation was kept simple to match the assignment scope.

## Dependencies

No external libraries were used.  
Only Python standard libraries were used (`json`, `os`, `datetime`).

As a result, `requirements.txt` is intentionally empty.