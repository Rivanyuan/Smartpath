from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class UserCreate(BaseModel):
    username: str
    password: str
    role: str = "student"  # "student" or "teacher"

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    role: str

    class Config:
        orm_mode = True
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None

class SubChapterResponse(BaseModel):
    id: int
    material_id: int
    title: str
    content: str
    order: int
    status: Optional[str] = "understood" # student's understanding status

    class Config:
        orm_mode = True
        from_attributes = True

class MaterialResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    order: int
    status: str = "locked"  # "locked", "unlocked", "completed"
    score: Optional[float] = None

    class Config:
        orm_mode = True
        from_attributes = True

class MaterialDetailResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    order: int
    status: str = "locked"
    sub_chapters: List[SubChapterResponse]

    class Config:
        orm_mode = True
        from_attributes = True

class QuestionResponse(BaseModel):
    id: int
    sub_chapter_id: int
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    difficulty: int
    weight: float
    question_index: int  # 1-based index in the quiz

class StartQuizResponse(BaseModel):
    session_id: str
    first_question: Optional[QuestionResponse] = None
    total_questions: int

class SubmitAnswerRequest(BaseModel):
    session_id: str
    selected_option: str  # "A", "B", "C", "D"

class SubmitAnswerResponse(BaseModel):
    is_correct: bool
    correct_option: str # display correct option to student after answering
    next_question: Optional[QuestionResponse] = None
    is_finished: bool
    current_difficulty: int

class QuizResultResponse(BaseModel):
    score: float
    is_passed: bool
    correct_count: int
    total_questions: int
    recommendations: List[dict]  # list of {sub_chapter_id, title, material_id} for remediation

class SubChapterFailStat(BaseModel):
    sub_chapter_id: int
    title: str
    material_title: str
    fail_count: int

class TeacherDashboardStats(BaseModel):
    total_students: int
    average_score: float
    pass_rate: float
    failed_sub_chapters: List[SubChapterFailStat]
