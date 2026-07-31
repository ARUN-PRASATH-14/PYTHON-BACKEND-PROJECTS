import uuid
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import HTTPException, status
from app.database.database import get_problems_table, ProblemQuery
from app.models.problem import ProblemCreate, ProblemUpdate


class ProblemService:
    @staticmethod
    def get_user_problems(
        user_id: str,
        difficulty: Optional[str] = None,
        platform: Optional[str] = None,
        topic: Optional[str] = None,
        search: Optional[str] = None
    ) -> List[dict]:
        """Retrieves and filters solved coding problems for a user."""
        problems_table = get_problems_table()
        records = problems_table.search(ProblemQuery.user_id == user_id)

        filtered = []
        for prob in records:
            if difficulty and prob.get("difficulty", "").lower() != difficulty.lower():
                continue
            if platform and prob.get("platform", "").lower() != platform.lower():
                continue
            if topic and prob.get("topic", "").lower() != topic.lower():
                continue
            if search:
                term = search.lower()
                title_match = term in prob.get("title", "").lower()
                topic_match = term in prob.get("topic", "").lower()
                notes_match = term in prob.get("notes", "").lower()
                if not (title_match or topic_match or notes_match):
                    continue
            filtered.append(prob)

        # Sort by solved_date descending
        filtered.sort(key=lambda p: p.get("solved_date", ""), reverse=True)
        return filtered

    @staticmethod
    def create_problem(user_id: str, prob_data: ProblemCreate) -> dict:
        """Logs a newly solved coding problem."""
        problems_table = get_problems_table()
        prob_id = str(uuid.uuid4())
        today_str = prob_data.solved_date or datetime.now(timezone.utc).strftime("%Y-%m-%d")
        now = datetime.now(timezone.utc).isoformat()

        prob_doc = {
            "id": prob_id,
            "user_id": user_id,
            "title": prob_data.title,
            "platform": prob_data.platform.value if hasattr(prob_data.platform, "value") else prob_data.platform,
            "difficulty": prob_data.difficulty.value if hasattr(prob_data.difficulty, "value") else prob_data.difficulty,
            "topic": prob_data.topic,
            "problem_url": prob_data.problem_url,
            "notes": prob_data.notes or "",
            "time_taken_minutes": prob_data.time_taken_minutes or 0,
            "solved_date": today_str,
            "created_at": now
        }

        problems_table.insert(prob_doc)
        return prob_doc

    @staticmethod
    def get_problem_by_id(user_id: str, prob_id: str) -> dict:
        """Fetches a specific coding problem by ID."""
        problems_table = get_problems_table()
        records = problems_table.search((ProblemQuery.user_id == user_id) & (ProblemQuery.id == prob_id))
        if not records:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coding problem record not found.")
        return records[0]

    @staticmethod
    def update_problem(user_id: str, prob_id: str, prob_data: ProblemUpdate) -> dict:
        """Updates a coding problem record."""
        problems_table = get_problems_table()
        existing = ProblemService.get_problem_by_id(user_id, prob_id)

        update_fields = {}
        for field, val in prob_data.dict(exclude_unset=True).items():
            if val is not None:
                if hasattr(val, "value"):
                    update_fields[field] = val.value
                else:
                    update_fields[field] = val

        problems_table.update(update_fields, (ProblemQuery.user_id == user_id) & (ProblemQuery.id == prob_id))
        existing.update(update_fields)
        return existing

    @staticmethod
    def delete_problem(user_id: str, prob_id: str) -> bool:
        """Deletes a coding problem record."""
        problems_table = get_problems_table()
        ProblemService.get_problem_by_id(user_id, prob_id)  # Validate ownership
        problems_table.remove((ProblemQuery.user_id == user_id) & (ProblemQuery.id == prob_id))
        return True
