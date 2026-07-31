from collections import Counter
from datetime import datetime, timedelta, timezone
from typing import Dict, Any
from app.database.database import get_tasks_table, get_problems_table, TaskQuery, ProblemQuery


class AnalyticsService:
    @staticmethod
    def get_analytics_data(user_id: str) -> Dict[str, Any]:
        """Generates chart distributions (Topics, Difficulties, Platforms, Weekly Solved Timeline) for analytics page."""
        tasks_table = get_tasks_table()
        problems_table = get_problems_table()

        tasks = tasks_table.search(TaskQuery.user_id == user_id)
        problems = problems_table.search(ProblemQuery.user_id == user_id)

        # 1. Topic distribution (combining tasks & problems)
        topic_counts = Counter()
        for t in tasks:
            if t.get("topic"):
                topic_counts[t["topic"]] += 1
        for p in problems:
            if p.get("topic"):
                topic_counts[p["topic"]] += 1

        topic_labels = list(topic_counts.keys())
        topic_data = list(topic_counts.values())

        # 2. Difficulty distribution
        diff_counts = Counter({"Easy": 0, "Medium": 0, "Hard": 0})
        for p in problems:
            diff = p.get("difficulty", "Medium").capitalize()
            if diff in diff_counts:
                diff_counts[diff] += 1
            else:
                diff_counts["Medium"] += 1

        diff_labels = ["Easy", "Medium", "Hard"]
        diff_data = [diff_counts["Easy"], diff_counts["Medium"], diff_counts["Hard"]]

        # 3. Platform distribution
        platform_counts = Counter()
        for p in problems:
            plat = p.get("platform", "Other")
            platform_counts[plat] += 1

        platform_labels = list(platform_counts.keys()) if platform_counts else ["None"]
        platform_data = list(platform_counts.values()) if platform_counts else [0]

        # 4. Solved timeline over last 7 days (Daily Activity Bar Chart)
        today = datetime.now(timezone.utc).date()
        past_7_days = [today - timedelta(days=i) for i in range(6, -1, -1)]

        daily_solved_map = {d.strftime("%Y-%m-%d"): 0 for d in past_7_days}
        daily_tasks_map = {d.strftime("%Y-%m-%d"): 0 for d in past_7_days}

        for p in problems:
            s_date = p.get("solved_date")
            if s_date in daily_solved_map:
                daily_solved_map[s_date] += 1

        for t in tasks:
            if t.get("completed") and t.get("updated_at"):
                u_date = t["updated_at"].split("T")[0]
                if u_date in daily_tasks_map:
                    daily_tasks_map[u_date] += 1

        timeline_labels = [d.strftime("%a (%b %d)") for d in past_7_days]
        timeline_solved = [daily_solved_map[d.strftime("%Y-%m-%d")] for d in past_7_days]
        timeline_tasks = [daily_tasks_map[d.strftime("%Y-%m-%d")] for d in past_7_days]

        # Identify weak areas (topics with pending tasks or low problem solve count)
        topic_completion = {}
        for topic in topic_counts:
            t_tasks = [t for t in tasks if t.get("topic") == topic]
            p_probs = [p for p in problems if p.get("topic") == topic]
            c_tasks = len([t for t in t_tasks if t.get("completed")])
            total_t = len(t_tasks)
            pct = (c_tasks / total_t * 100) if total_t > 0 else 50.0
            topic_completion[topic] = {
                "solved_count": len(p_probs),
                "completion_pct": round(pct, 1),
                "total_tasks": total_t
            }

        return {
            "topic_distribution": {
                "labels": topic_labels if topic_labels else ["No Topics Yet"],
                "data": topic_data if topic_data else [0]
            },
            "difficulty_distribution": {
                "labels": diff_labels,
                "data": diff_data
            },
            "platform_distribution": {
                "labels": platform_labels,
                "data": platform_data
            },
            "activity_timeline": {
                "labels": timeline_labels,
                "solved_problems": timeline_solved,
                "completed_tasks": timeline_tasks
            },
            "topic_analytics": topic_completion
        }
