# PrepTrack - Placement & Technical Interview Tracker 🚀

PrepTrack is a clean, practical web application designed for students and junior developers to track daily interview preparation tasks, solved coding problems, active study streaks, and placement analytics.

Built with **FastAPI**, **TinyDB**, **Tailwind CSS**, and **Vanilla JavaScript**.

---

## 🌟 Features

- **📊 Dashboard Overview**: Real-time stats (Total Tasks, Completed Tasks, Pending Tasks, Solved Problems, Active Streak, Total Study Hours).
- **📋 Daily Task Tracker**: Create, edit, and filter tasks by topic, status, and category (**Coding Practice**, **Concept Revision**, **Mock Interview**, **System Design**, **Behavioral Prep**).
- **💻 Coding Problem Tracker**: Keep track of questions solved on **LeetCode**, **HackerRank**, **GeeksforGeeks**, **CodeChef**, and **Codeforces**. Record difficulty levels, solution approach notes, and time spent.
- **🔥 Active Streak & Time Tracker**: Automatic daily streak counter and study time tracking.
- **📈 Visual Analytics**: Interactive Chart.js charts displaying topic distributions, difficulty breakdowns, platform stats, and 7-day preparation trends.
- **🔐 Multi-User JWT Auth & Password Reset**: Secure user registration, password hashing with `bcrypt`, JWT authentication, and interactive password visibility toggles (`fa-eye`).

---

## 🛠️ Tech Stack

- **Backend**: FastAPI, Pydantic, TinyDB, PyJWT, bcrypt
- **Frontend**: HTML5, Tailwind CSS, Vanilla JavaScript, Chart.js, FontAwesome 6
- **Server**: Uvicorn

---

## 📂 Folder Structure

```
PrepTrack/
├── app/
│   ├── main.py                     # FastAPI application entrypoint & static route mounting
│   ├── database/
│   │   ├── database.py             # TinyDB instance & JSON integrity auto-healing guard
│   │   └── preptrack_db.json       # Local database JSON storage
│   ├── models/
│   │   ├── user.py                 # Auth & user schemas
│   │   ├── task.py                 # Task schemas & category validation
│   │   └── problem.py              # Coding problem schemas
│   ├── routes/
│   │   ├── auth.py                 # Auth endpoints (/api/auth)
│   │   ├── tasks.py                # Task endpoints (/api/tasks)
│   │   ├── problems.py             # Problem endpoints (/api/problems)
│   │   ├── progress.py             # Summary metrics (/api/progress)
│   │   └── analytics.py            # Analytics chart endpoints (/api/analytics)
│   ├── services/
│   │   ├── auth_service.py         # Registration & auth business logic
│   │   ├── task_service.py         # Task CRUD logic
│   │   ├── problem_service.py      # Coding problem tracker logic
│   │   ├── progress_service.py     # Streaks & study time calculations
│   │   └── analytics_service.py    # Chart aggregation algorithms
│   └── utils/
│       └── helpers.py              # Direct bcrypt password hashing & JWT token validation
├── templates/
│   └── index.html                  # Main application UI template (Tailwind CSS + Rich UI)
├── static/
│   ├── style.css                   # Custom styling & glassmorphism components
│   └── script.js                   # Application state, Fetch API handlers & Chart.js logic
├── requirements.txt                # Dependency list
└── README.md                       # Documentation
```

---

## 🚀 How to Run

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Start Server**:
   ```bash
   uvicorn app.main:app --port 8000 --reload
   ```

3. **Open Application**:
   - Web App: [http://127.0.0.1:8000](http://127.0.0.1:8000)
   - API Docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
