# Mergington High School Activities API

A super simple FastAPI application that allows students to view and sign up for extracurricular activities.

## Features

- View all available extracurricular activities
- Publicly view activity participants
- Teacher login to register or unregister students

## Getting Started

1. Install the dependencies:

   ```
   pip install fastapi uvicorn
   ```

2. Run the application:

   ```
   uvicorn src.app:app --reload
   ```

3. Open your browser and go to:
   - API documentation: http://localhost:8000/docs
   - Alternative documentation: http://localhost:8000/redoc

## API Endpoints

| Method | Endpoint                                                             | Description                                                    |
| ------ | -------------------------------------------------------------------- | -------------------------------------------------------------- |
| GET    | `/activities`                                                        | Publicly list activities and participants                     |
| POST   | `/auth/teacher`                                                      | Validate teacher credentials using HTTP Basic authentication  |
| POST   | `/activities/{activity_name}/signup?email=student@mergington.edu`    | Register a student (teacher authentication required)          |
| DELETE | `/activities/{activity_name}/unregister?email=student@mergington.edu` | Unregister a student (teacher authentication required)        |

### Adding teacher accounts

The backend reads `src/teachers.json`. It stores salted PBKDF2 password hashes,
not plaintext passwords. Add a teacher interactively from the repository root:

```sh
python scripts/create_teacher.py
```

Commit the resulting credentials file so the backend can validate teacher
accounts. Keep deployments behind HTTPS because HTTP Basic credentials are sent
with each authenticated request. Anyone may view activity rosters, but only
authenticated teachers can make registration changes.

## Data Model

The application uses a simple data model with meaningful identifiers:

1. **Activities** - Uses activity name as identifier:

   - Description
   - Schedule
   - Maximum number of participants allowed
   - List of student emails who are signed up

2. **Students** - Uses email as identifier:
   - Name
   - Grade level

All data is stored in memory, which means data will be reset when the server restarts.
