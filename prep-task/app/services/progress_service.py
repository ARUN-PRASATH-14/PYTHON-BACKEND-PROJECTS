from datetime import datetime, timedelta, timezone
from typing import Dict, Any, List
from app.database.database import get_tasks_table, get_problems_table, TaskQuery, ProblemQuery
from app.utils.helpers import calculate_streak


class ProgressService:
    @staticmethod
    def get_progress_summary(user_id: str) -> Dict[str, Any]:
        """Calculates total progress, daily/weekly stats, study hours, active streaks, and recent activities."""
        tasks_table = get_tasks_table()
        problems_table = get_problems_table()

        tasks = tasks_table.search(TaskQuery.user_id == user_id)
        problems = problems_table.search(ProblemQuery.user_id == user_id)

        total_tasks = len(tasks)
        completed_tasks = len([t for t in tasks if t.get("completed", False)])
        pending_tasks = total_tasks - completed_tasks
        solved_problems = len(problems)

        completion_percentage = (
            round((completed_tasks / total_tasks) * 100, 1) if total_tasks > 0 else 0.0
        )

        # Group tasks by assigned/created date for strict streak evaluation
        tasks_by_date = {}
        for t in tasks:
            date_str = t.get("due_date") or (t.get("created_at", "").split("T")[0] if t.get("created_at") else None)
            if date_str:
                tasks_by_date.setdefault(date_str, []).append(t)

        activity_dates = []

        # A date is active ONLY when ALL tasks assigned on that date are 100% completed
        for date_str, day_tasks in tasks_by_date.items():
            if day_tasks and all(t.get("completed", False) for t in day_tasks):
                activity_dates.append(date_str)

        # Also add dates where coding problems were solved
        for p in problems:
            if p.get("solved_date") and p.get("solved_date") not in activity_dates:
                activity_dates.append(p.get("solved_date"))

        current_streak = calculate_streak(activity_dates)

        # Total study hours: Sum of completed tasks study time + solved coding problems time
        task_hours = sum([(t.get("study_time_minutes", 45) / 60.0) for t in tasks if t.get("completed", False)])
        problem_hours = sum([(p.get("time_taken_minutes", 0) / 60.0) for p in problems])
        total_study_hours = round(task_hours + problem_hours, 1)



        # Activity in last 7 days vs previous 7 days
        today = datetime.now(timezone.utc).date()
        seven_days_ago = today - timedelta(days=7)

        weekly_solved = 0
        for p in problems:
            if p.get("solved_date"):
                try:
                    p_date = datetime.strptime(p["solved_date"], "%Y-%m-%d").date()
                    if p_date >= seven_days_ago:
                        weekly_solved += 1
                except ValueError:
                    pass

        # Build recent activity feed (top 5 recent items)
        activities = []
        for t in sorted(tasks, key=lambda item: item.get("updated_at", ""), reverse=True)[:5]:
            activities.append({
                "type": "task",
                "title": t.get("title"),
                "status": "Completed" if t.get("completed") else "Updated",
                "timestamp": t.get("updated_at") or t.get("created_at"),
                "badge": t.get("topic")
            })

        for p in sorted(problems, key=lambda item: item.get("created_at", ""), reverse=True)[:5]:
            activities.append({
                "type": "problem",
                "title": f"Solved '{p.get('title')}' on {p.get('platform')}",
                "status": p.get("difficulty"),
                "timestamp": p.get("created_at"),
                "badge": p.get("topic")
            })

        # Sort combined recent activities by timestamp descending
        activities.sort(key=lambda a: a.get("timestamp", ""), reverse=True)
        recent_activity = activities[:6]

        return {
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "pending_tasks": pending_tasks,
            "solved_problems": solved_problems,
            "completion_percentage": completion_percentage,
            "current_streak": current_streak,
            "total_study_hours": total_study_hours,
            "weekly_solved_problems": weekly_solved,
            "recent_activity": recent_activity
        }
