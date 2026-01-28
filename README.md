# Task Manager Backend

A robust Django REST Framework backend for the Task Manager application, featuring authentication, task management, analytics, and third-party integrations (GitHub & SendGrid).

## � Local Setup

### Prerequisites
- Python 3.8+
- pip (Python package manager)
- Git

### Installation

1. **Clone the repository:**
   ```bash
   git clone <repository_url>
   cd task-manager-backend
   ```

2. **Create and activate a virtual environment:**
   ```bash
   # Windows
   python -m venv venv
   .\venv\Scripts\activate

   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Variables:**
   - Copy the example environment file:
     ```bash
     cp .env.example .env
     ```
   - Open `.env` and configure the following variables:
     - `SECRET_KEY`: Your Django secret key
     - `DEBUG`: Set to `True` for development
     - `DATABASE_URL`: Connection string for your database (PostgreSQL/SQLite)
     - `SUPABASE_JWT_SECRET`: Secret for Supabase authentication
     - `GITHUB_API_TOKEN`: Your GitHub Personal Access Token (for deeper API integration)
     - `SENDGRID_API_KEY`: Your SendGrid API Key
     - `SENDGRID_FROM_EMAIL`: Verified sender email for SendGrid

### Database & Migrations

1. **Apply Migrations:**
   Run the following command to set up your database schema:
   ```bash
   python manage.py migrate
   ```

2. **Create a Superuser (Optional):**
   To access the Django Admin interface:
   ```bash
   python manage.py createsuperuser
   ```

### Running the Server

Start the Django development server:
```bash
python manage.py runserver
```

The backend API will be accessible at `http://127.0.0.1:8000/`.

---

## � Features & Testing

### 1. Authentication (Supabase)
- **Flow**: Authentication is handled via Supabase on the frontend.
- **Backend Verification**: The backend verifies Supabase JWT tokens for protected endpoints.

### 2. Task Management (CRUD)
- **How to Test**:
  1. Use Postman or the Frontend UI.
  2. **Create**: POST `/api/tasks/` with `{ title, description, due_date, status, priority }`.
  3. **Read**: GET `/api/tasks/` to list all tasks.
  4. **Update**: PUT/PATCH `/api/tasks/<id>/` to modify task details.
  5. **Delete**: DELETE `/api/tasks/<id>/` to remove a task.
- **UI Flow**: Go to the Dashboard -> Click "Add Task" -> Fill form -> Verify task appears in list -> Edit/Delete task.

### 3. Analytics & Visualization
- **Path**: `/api/analytics/dashboard/`
- **Features**: Returns statistics on task completion, priority distribution, and weekly activity.
- **Frontend Path**: View these charts on the main Dashboard page.

### 4. Third-Party Integration: GitHub Reports
- **Feature**: Fetches repository data and commit statistics for a given user.
- **API Path**: `/api/integrations/github/repos/?username=<github_username>`
- **How to Test**:
  1. Access the API endpoint with a valid username.
  2. Frontend: Navigate to `/git-report`, enter a GitHub username, and view the generated report card with repo stats and commit counts.

### 5. Third-Party Integration: Email Notifications (SendGrid)
- **Feature**: Sends email alerts for task deadlines or updates.
- **Trigger**: Automatically triggered on specific task actions if configured.

---

## 🌍 Deployment

### Deployment Notes
- **Platform**: Recommended deployment on Railway, Heroku, or Render.
- **Database**: Use a managed PostgreSQL instance (e.g., Supabase or Railway Postgres).
- **Environment**: Ensure all `.env` variables are set in the production environment settings.
- **Static Files**: Run `python manage.py collectstatic` during the build process.
