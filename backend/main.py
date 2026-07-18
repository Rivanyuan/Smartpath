import os
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional

from fastapi import FastAPI, Depends, HTTPException, status, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from pydantic import BaseModel
from jose import JWTError, jwt
import bcrypt

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    except Exception:
        return False

from backend.database import engine, Base, get_db
from backend.models import User, Material, SubChapter, Question, UserProgress, StudentUnderstanding, QuizAttempt, QuizAnswer
from backend.schemas import (
    UserCreate, UserLogin, UserResponse, Token,
    MaterialResponse, MaterialDetailResponse, SubChapterResponse,
    StartQuizResponse, QuestionResponse, SubmitAnswerRequest, SubmitAnswerResponse,
    QuizResultResponse, TeacherDashboardStats, SubChapterFailStat
)

# Initialize database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="SmartPath API", description="Backend API for SmartPath E-Learning with Adaptive Quiz")

# Enable CORS for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# JWT Configurations
SECRET_KEY = "smartpath-very-secret-security-key-for-jwt-tokens"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 120

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# Helper to verify token and get current user
from fastapi.security import OAuth2PasswordBearer
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/login", auto_error=False)

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if not token:
        raise credentials_exception
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise credentials_exception
    return user

def get_current_teacher(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != "teacher":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Hanya pengajar yang dapat mengakses halaman ini."
        )
    return current_user


# In-memory Quiz Sessions store
# session_id -> {
#    "user_id": int,
#    "material_id": int,
#    "sub_chapter_ids": [int],
#    "current_index": int,     # current sub-chapter index (0-based)
#    "difficulty": int,        # current difficulty (1 = Easy, 2 = Medium, 3 = Hard)
#    "incorrect_sub_chapters": [int],
#    "history": [{"sub_chapter_id": int, "question_id": int, "difficulty": int, "weight": float, "selected_option": str, "is_correct": bool}]
# }
quiz_sessions: Dict[str, dict] = {}


# --- AUTH ENDPOINTS ---

@app.post("/api/register", response_model=UserResponse)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user_in.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username sudah terdaftar.")
    
    hashed_password = hash_password(user_in.password)
    new_user = User(
        username=user_in.username,
        password_hash=hashed_password,
        role=user_in.role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Initialize UserProgress if student
    if new_user.role == "student":
        materials = db.query(Material).order_by(Material.order).all()
        for idx, mat in enumerate(materials):
            progress = UserProgress(
                user_id=new_user.id,
                material_id=mat.id,
                status="unlocked" if idx == 0 else "locked"
            )
            db.add(progress)
        db.commit()

    return new_user

@app.post("/api/login", response_model=Token)
def login(user_in: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == user_in.username).first()
    if not user or not verify_password(user_in.password, user.password_hash):
        raise HTTPException(status_code=400, detail="Username atau password salah.")
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role},
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/api/user/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


# --- MATERIAL ENDPOINTS ---

@app.get("/api/materials", response_model=List[MaterialResponse])
def get_materials(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    materials = db.query(Material).order_by(Material.order).all()
    
    # If user is a teacher, all materials are unlocked
    if current_user.role == "teacher":
        return [
            MaterialResponse(
                id=m.id, title=m.title, description=m.description, order=m.order,
                status="unlocked", score=None
            ) for m in materials
        ]
        
    # Get user progress mapping
    progress_list = db.query(UserProgress).filter(UserProgress.user_id == current_user.id).all()
    progress_map = {p.material_id: p for p in progress_list}

    res = []
    for m in materials:
        prog = progress_map.get(m.id)
        status_val = prog.status if prog else "locked"
        score_val = prog.score if prog else None
        res.append(
            MaterialResponse(
                id=m.id, title=m.title, description=m.description, order=m.order,
                status=status_val, score=score_val
            )
        )
    return res

@app.get("/api/materials/{material_id}", response_model=MaterialDetailResponse)
def get_material_detail(material_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    material = db.query(Material).filter(Material.id == material_id).first()
    if not material:
        raise HTTPException(status_code=404, detail="Materi tidak ditemukan.")

    # Check progress status
    status_val = "unlocked"
    if current_user.role == "student":
        prog = db.query(UserProgress).filter(
            UserProgress.user_id == current_user.id,
            UserProgress.material_id == material_id
        ).first()
        if not prog or prog.status == "locked":
            raise HTTPException(status_code=403, detail="Materi ini masih terkunci.")
        status_val = prog.status

    # Sub-chapters listing
    sub_chapters = db.query(SubChapter).filter(SubChapter.material_id == material_id).order_by(SubChapter.order).all()
    
    # Sub-chapter understandings for the student
    understanding_map = {}
    if current_user.role == "student":
        understandings = db.query(StudentUnderstanding).filter(
            StudentUnderstanding.user_id == current_user.id
        ).all()
        understanding_map = {u.sub_chapter_id: u.status for u in understandings}

    sub_chapter_responses = []
    for sc in sub_chapters:
        sub_chapter_responses.append(
            SubChapterResponse(
                id=sc.id,
                material_id=sc.material_id,
                title=sc.title,
                content=sc.content,
                order=sc.order,
                status=understanding_map.get(sc.id, "understood")
            )
        )

    return MaterialDetailResponse(
        id=material.id,
        title=material.title,
        description=material.description,
        order=material.order,
        status=status_val,
        sub_chapters=sub_chapter_responses
    )


# --- ADAPTIVE QUIZ ENGINE ENDPOINTS ---

@app.post("/api/quiz/start", response_model=StartQuizResponse)
def start_quiz(payload: dict, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    material_id = payload.get("material_id")
    if not material_id:
        raise HTTPException(status_code=400, detail="material_id harus dikirimkan.")

    material = db.query(Material).filter(Material.id == material_id).first()
    if not material:
        raise HTTPException(status_code=404, detail="Materi tidak ditemukan.")

    # Fetch sub-chapters
    sub_chapters = db.query(SubChapter).filter(SubChapter.material_id == material_id).order_by(SubChapter.order).all()
    if not sub_chapters:
        raise HTTPException(status_code=400, detail="Materi tidak memiliki sub-bab kuis.")

    sub_chapter_ids = [sc.id for sc in sub_chapters]

    # Baseline question logic: Start with Medium (Difficulty = 2) for the first sub-chapter
    first_sc_id = sub_chapter_ids[0]
    initial_difficulty = 2

    # Fetch question for the first sub-chapter with difficulty = 2
    question = db.query(Question).filter(
        Question.sub_chapter_id == first_sc_id,
        Question.difficulty == initial_difficulty
    ).first()

    # Fallback if no medium question, get any question from that sub-chapter
    if not question:
        question = db.query(Question).filter(Question.sub_chapter_id == first_sc_id).first()
        if not question:
            raise HTTPException(status_code=404, detail="Soal untuk sub-bab pertama tidak ditemukan.")
        initial_difficulty = question.difficulty

    # Create new quiz session
    session_id = str(uuid.uuid4())
    quiz_sessions[session_id] = {
        "user_id": current_user.id,
        "material_id": material_id,
        "sub_chapter_ids": sub_chapter_ids,
        "current_index": 0,
        "difficulty": initial_difficulty,
        "incorrect_sub_chapters": [],
        "history": []
    }

    first_question_resp = QuestionResponse(
        id=question.id,
        sub_chapter_id=question.sub_chapter_id,
        question_text=question.question_text,
        option_a=question.option_a,
        option_b=question.option_b,
        option_c=question.option_c,
        option_d=question.option_d,
        difficulty=question.difficulty,
        weight=question.weight,
        question_index=1
    )

    return StartQuizResponse(
        session_id=session_id,
        first_question=first_question_resp,
        total_questions=len(sub_chapter_ids)
    )

@app.post("/api/quiz/submit-answer", response_model=SubmitAnswerResponse)
def submit_answer(req: SubmitAnswerRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    session = quiz_sessions.get(req.session_id)
    if not session or session["user_id"] != current_user.id:
        raise HTTPException(status_code=404, detail="Sesi kuis tidak aktif atau tidak valid.")

    current_idx = session["current_index"]
    sub_chapters = session["sub_chapter_ids"]
    curr_sc_id = sub_chapters[current_idx]
    curr_difficulty = session["difficulty"]

    # Retrieve current active question
    # Find the question in DB that is currently selected
    # To be precise, we match the sub_chapter_id and the difficulty we chose
    question = db.query(Question).filter(
        Question.sub_chapter_id == curr_sc_id,
        Question.difficulty == curr_difficulty
    ).first()

    # Fallback in case of mismatch
    if not question:
        question = db.query(Question).filter(Question.sub_chapter_id == curr_sc_id).first()
        if not question:
            raise HTTPException(status_code=404, detail="Soal tidak ditemukan.")

    # Check correctness
    is_correct = (req.selected_option.strip().upper() == question.correct_option.strip().upper())

    # Record answer in history
    session["history"].append({
        "sub_chapter_id": curr_sc_id,
        "question_id": question.id,
        "difficulty": curr_difficulty,
        "weight": question.weight,
        "selected_option": req.selected_option,
        "is_correct": is_correct
    })

    # Adapt difficulty for next question
    if is_correct:
        # Increase difficulty level by 1, cap at 3 (Hard)
        next_difficulty = min(3, curr_difficulty + 1)
    else:
        # Decrease difficulty level to base level (1 = Easy)
        next_difficulty = 1
        # Track sub-chapter as not understood
        if curr_sc_id not in session["incorrect_sub_chapters"]:
            session["incorrect_sub_chapters"].append(curr_sc_id)

    # Move to the next sub-chapter
    next_idx = current_idx + 1
    session["current_index"] = next_idx
    session["difficulty"] = next_difficulty

    is_finished = (next_idx >= len(sub_chapters))
    next_question_resp = None

    if not is_finished:
        next_sc_id = sub_chapters[next_idx]
        # Fetch question for the next sub-chapter at the newly adapted difficulty
        next_question = db.query(Question).filter(
            Question.sub_chapter_id == next_sc_id,
            Question.difficulty == next_difficulty
        ).first()

        # Fallback if specific difficulty doesn't exist
        if not next_question:
            next_question = db.query(Question).filter(Question.sub_chapter_id == next_sc_id).first()
            if not next_question:
                raise HTTPException(status_code=404, detail="Soal selanjutnya tidak ditemukan.")
            session["difficulty"] = next_question.difficulty

        next_question_resp = QuestionResponse(
            id=next_question.id,
            sub_chapter_id=next_question.sub_chapter_id,
            question_text=next_question.question_text,
            option_a=next_question.option_a,
            option_b=next_question.option_b,
            option_c=next_question.option_c,
            option_d=next_question.option_d,
            difficulty=next_question.difficulty,
            weight=next_question.weight,
            question_index=next_idx + 1
        )

    return SubmitAnswerResponse(
        is_correct=is_correct,
        correct_option=question.correct_option,
        next_question=next_question_resp,
        is_finished=is_finished,
        current_difficulty=next_difficulty
    )

@app.post("/api/quiz/finish", response_model=QuizResultResponse)
def finish_quiz(payload: dict, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    session_id = payload.get("session_id")
    session = quiz_sessions.get(session_id)
    if not session or session["user_id"] != current_user.id:
        raise HTTPException(status_code=404, detail="Sesi kuis tidak valid atau tidak ditemukan.")

    if session["current_index"] < len(session["sub_chapter_ids"]):
        raise HTTPException(status_code=400, detail="Kuis belum selesai.")

    history = session["history"]
    material_id = session["material_id"]

    # Calculate Score: (Sum of weights of correct answers) / (Sum of weights of all attempted questions) * 100
    total_weight = sum([h["weight"] for h in history])
    correct_weight = sum([h["weight"] for h in history if h["is_correct"]])
    
    score = 0.0
    if total_weight > 0:
        score = round((correct_weight / total_weight) * 100, 2)

    correct_count = sum([1 for h in history if h["is_correct"]])
    is_passed = (score >= 70.0)

    # 1. Save QuizAttempt to Database
    attempt = QuizAttempt(
        user_id=current_user.id,
        material_id=material_id,
        score=score,
        is_passed=is_passed
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    # Save answers in DB
    for h in history:
        answer = QuizAnswer(
            attempt_id=attempt.id,
            sub_chapter_id=h["sub_chapter_id"],
            question_id=h["question_id"],
            selected_option=h["selected_option"],
            is_correct=h["is_correct"]
        )
        db.add(answer)
    db.commit()

    # 2. Update Student Understanding for all sub-chapters in this material
    for sub_chapter_id in session["sub_chapter_ids"]:
        status_val = "not_understood" if sub_chapter_id in session["incorrect_sub_chapters"] else "understood"
        
        understanding = db.query(StudentUnderstanding).filter(
            StudentUnderstanding.user_id == current_user.id,
            StudentUnderstanding.sub_chapter_id == sub_chapter_id
        ).first()

        if understanding:
            understanding.status = status_val
        else:
            understanding = StudentUnderstanding(
                user_id=current_user.id,
                sub_chapter_id=sub_chapter_id,
                status=status_val
            )
            db.add(understanding)
    db.commit()

    # 3. Update UserProgress status
    progress = db.query(UserProgress).filter(
        UserProgress.user_id == current_user.id,
        UserProgress.material_id == material_id
    ).first()

    if progress:
        # Save score, mark completed if passed
        progress.score = score
        if is_passed:
            progress.status = "completed"
            
            # Unlock next material
            current_material = db.query(Material).filter(Material.id == material_id).first()
            next_material = db.query(Material).filter(Material.order > current_material.order).order_by(Material.order).first()
            if next_material:
                next_progress = db.query(UserProgress).filter(
                    UserProgress.user_id == current_user.id,
                    UserProgress.material_id == next_material.id
                ).first()
                if next_progress and next_progress.status == "locked":
                    next_progress.status = "unlocked"
    db.commit()

    # 4. Generate recommendations based on failed sub-chapters
    recommendations = []
    if session["incorrect_sub_chapters"]:
        remedials = db.query(SubChapter).filter(SubChapter.id.in_(session["incorrect_sub_chapters"])).all()
        for r in remedials:
            recommendations.append({
                "sub_chapter_id": r.id,
                "title": r.title,
                "material_id": r.material_id
            })

    # Clear memory session
    del quiz_sessions[session_id]

    return QuizResultResponse(
        score=score,
        is_passed=is_passed,
        correct_count=correct_count,
        total_questions=len(history),
        recommendations=recommendations
    )


# --- TEACHER ANALYTICS DASHBOARD ---

@app.get("/api/teacher/dashboard", response_model=TeacherDashboardStats)
def get_dashboard_stats(current_user: User = Depends(get_current_teacher), db: Session = Depends(get_db)):
    # 1. Total student count
    total_students = db.query(User).filter(User.role == "student").count()

    # 2. Average score across all quiz attempts
    attempts = db.query(QuizAttempt).all()
    average_score = 0.0
    pass_rate = 0.0

    if attempts:
        average_score = round(sum([a.score for a in attempts]) / len(attempts), 2)
        passed_attempts = sum([1 for a in attempts if a.is_passed])
        pass_rate = round((passed_attempts / len(attempts)) * 100, 2)

    # 3. Failed sub-chapters aggregate
    # Counts how many times students currently have each sub-chapter marked as "not_understood"
    fail_records = db.query(
        StudentUnderstanding.sub_chapter_id,
        SubChapter.title.label("sub_chapter_title"),
        Material.title.label("material_title")
    ).join(
        SubChapter, StudentUnderstanding.sub_chapter_id == SubChapter.id
    ).join(
        Material, SubChapter.material_id == Material.id
    ).filter(
        StudentUnderstanding.status == "not_understood"
    ).all()

    # Aggregate counts manually or via GROUP BY
    from sqlalchemy import func
    grouped_fails = db.query(
        StudentUnderstanding.sub_chapter_id,
        func.count(StudentUnderstanding.id).label("fail_count")
    ).filter(
        StudentUnderstanding.status == "not_understood"
    ).group_by(
        StudentUnderstanding.sub_chapter_id
    ).all()

    fail_count_map = {f[0]: f[1] for f in grouped_fails}

    # Build response list for sub-chapter stats
    sub_chapters = db.query(SubChapter).join(Material).all()
    failed_sub_chapters = []
    
    for sc in sub_chapters:
        fail_cnt = fail_count_map.get(sc.id, 0)
        if fail_cnt > 0:
            failed_sub_chapters.append(
                SubChapterFailStat(
                    sub_chapter_id=sc.id,
                    title=sc.title,
                    material_title=sc.material.title,
                    fail_count=fail_cnt
                )
            )

    # Sort failed sub-chapters by fail_count descending
    failed_sub_chapters.sort(key=lambda x: x.fail_count, reverse=True)

    return TeacherDashboardStats(
        total_students=total_students,
        average_score=average_score,
        pass_rate=pass_rate,
        failed_sub_chapters=failed_sub_chapters
    )


# --- STATIC FILES HOSTING ---

# Mount the frontend directory to serve the SPA
# If the directory exists, mount it
frontend_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.isdir(frontend_dir):
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")
else:
    @app.get("/")
    def read_root():
        return {"message": "SmartPath API Running! (Frontend folder not found)"}
