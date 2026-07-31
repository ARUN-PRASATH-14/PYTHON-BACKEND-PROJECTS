from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class DifficultyLevel(str, Enum):
    EASY = "Easy"
    MEDIUM = "Medium"
    HARD = "Hard"


class PlatformName(str, Enum):
    LEETCODE = "LeetCode"
    HACKERRANK = "HackerRank"
    CODECHEF = "CodeChef"
    GEEKSFORGEEKS = "GeeksforGeeks"
    CODEFORCES = "Codeforces"
    OTHER = "Other"


class ProblemCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=150, example="Two Sum")
    platform: PlatformName = Field(..., example=PlatformName.LEETCODE)
    difficulty: DifficultyLevel = Field(..., example=DifficultyLevel.EASY)
    topic: str = Field(..., min_length=2, max_length=100, example="Arrays & Hashing")
    problem_url: Optional[str] = Field(None, example="https://leetcode.com/problems/two-sum/")
    notes: Optional[str] = Field("", max_length=500, example="Used Hash Map for O(N) time complexity.")
    time_taken_minutes: Optional[int] = Field(20, ge=1, le=600, example=15)
    solved_date: Optional[str] = Field(None, example="2026-07-31")


class ProblemUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=2, max_length=150)
    platform: Optional[PlatformName] = None
    difficulty: Optional[DifficultyLevel] = None
    topic: Optional[str] = Field(None, min_length=2, max_length=100)
    problem_url: Optional[str] = None
    notes: Optional[str] = None
    time_taken_minutes: Optional[int] = Field(None, ge=1, le=600)
    solved_date: Optional[str] = None


class ProblemResponse(BaseModel):
    id: str
    user_id: str
    title: str
    platform: str
    difficulty: str
    topic: str
    problem_url: Optional[str] = None
    notes: str
    time_taken_minutes: int
    solved_date: str
    created_at: str
