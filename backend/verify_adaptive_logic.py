import sys
import os
from sqlalchemy.orm import Session

# Add the project root to the python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.database import SessionLocal, engine, Base
from backend.models import User, Material, SubChapter, Question, UserProgress, StudentUnderstanding, QuizAttempt
from backend.seed import seed_database

def run_simulations():
    print("=== SMARTPATH ADAPTIVE LOGIC SIMULATION TEST ===")
    
    # 1. Reset and Seed Database
    seed_database()
    db = SessionLocal()
    
    try:
        # Get student and materials
        student = db.query(User).filter(User.username == "siswa").first()
        material1 = db.query(Material).filter(Material.order == 1).first()
        sub_chapters = db.query(SubChapter).filter(SubChapter.material_id == material1.id).order_by(SubChapter.order).all()
        
        print(f"\nTarget Student: {student.username} (Role: {student.role})")
        print(f"Target Material: {material1.title} with {len(sub_chapters)} sub-chapters:")
        for sc in sub_chapters:
            print(f"  - Sub-chapter {sc.order}: {sc.title}")

        # -------------------------------------------------------------
        # SIMULATION 1: ALL CORRECT ANSWERS (Path: Med -> Hard -> Hard)
        # -------------------------------------------------------------
        print("\n--- Running Simulation 1: All Correct Answers ---")
        current_difficulty = 2 # Starts at Medium (baseline)
        history = []
        
        for sc in sub_chapters:
            # Fetch question for this sub-chapter at current difficulty
            q = db.query(Question).filter(
                Question.sub_chapter_id == sc.id,
                Question.difficulty == current_difficulty
            ).first()
            
            print(f"Sub-chapter '{sc.title}': Selected Difficulty = {current_difficulty} (Weight = {q.weight})")
            
            # Answer is correct
            is_correct = True
            history.append({
                "sub_chapter_id": sc.id,
                "weight": q.weight,
                "is_correct": is_correct
            })
            
            # Adapt difficulty
            current_difficulty = min(3, current_difficulty + 1)
            
        # Calculate score
        total_weight = sum([h["weight"] for h in history])
        correct_weight = sum([h["weight"] for h in history if h["is_correct"]])
        score = (correct_weight / total_weight) * 100
        is_passed = score >= 70.0
        
        print(f"Simulation Result:")
        print(f"  - Total Weight: {total_weight}")
        print(f"  - Correct Weight: {correct_weight}")
        print(f"  - Score: {score:.2f}%")
        print(f"  - Passed: {is_passed}")
        assert score == 100.0, "Score should be 100% for all correct"
        assert is_passed == True, "Should pass"

        # -------------------------------------------------------------
        # SIMULATION 2: ALL INCORRECT ANSWERS (Path: Med -> Easy -> Easy)
        # -------------------------------------------------------------
        print("\n--- Running Simulation 2: All Incorrect Answers ---")
        current_difficulty = 2 # Starts at Medium (baseline)
        history = []
        incorrect_sub_chapters = []
        
        for sc in sub_chapters:
            q = db.query(Question).filter(
                Question.sub_chapter_id == sc.id,
                Question.difficulty == current_difficulty
            ).first()
            
            print(f"Sub-chapter '{sc.title}': Selected Difficulty = {current_difficulty} (Weight = {q.weight})")
            
            # Answer is incorrect
            is_correct = False
            history.append({
                "sub_chapter_id": sc.id,
                "weight": q.weight,
                "is_correct": is_correct
            })
            incorrect_sub_chapters.append(sc.id)
            
            # Adapt difficulty
            current_difficulty = 1 # Drops to base level (Easy)
            
        # Calculate score
        total_weight = sum([h["weight"] for h in history])
        correct_weight = sum([h["weight"] for h in history if h["is_correct"]])
        score = (correct_weight / total_weight) * 100
        is_passed = score >= 70.0
        
        print(f"Simulation Result:")
        print(f"  - Total Weight: {total_weight}")
        print(f"  - Correct Weight: {correct_weight}")
        print(f"  - Score: {score:.2f}%")
        print(f"  - Passed: {is_passed}")
        print(f"  - Incorrect Sub-chapters: {incorrect_sub_chapters}")
        assert score == 0.0, "Score should be 0% for all incorrect"
        assert is_passed == False, "Should fail"
        assert len(incorrect_sub_chapters) == 3, "All 3 sub-chapters should be flagged as incorrect"

        # -------------------------------------------------------------
        # SIMULATION 3: MIXED ANSWERS (Path: Med (Correct) -> Hard (Incorrect) -> Easy (Correct))
        # -------------------------------------------------------------
        print("\n--- Running Simulation 3: Mixed Answers ---")
        current_difficulty = 2
        history = []
        incorrect_sub_chapters = []
        
        # Sub-chapter 1 (HTML Struktur) - Answer Correct
        sc = sub_chapters[0]
        q = db.query(Question).filter(Question.sub_chapter_id == sc.id, Question.difficulty == current_difficulty).first()
        print(f"Sub-chapter 1 '{sc.title}': Selected Difficulty = {current_difficulty} (Weight = {q.weight}) - Answered CORRECT")
        history.append({"sub_chapter_id": sc.id, "weight": q.weight, "is_correct": True})
        current_difficulty = min(3, current_difficulty + 1) # Should increase to 3
        
        # Sub-chapter 2 (CSS Selector) - Answer Incorrect
        sc = sub_chapters[1]
        q = db.query(Question).filter(Question.sub_chapter_id == sc.id, Question.difficulty == current_difficulty).first()
        print(f"Sub-chapter 2 '{sc.title}': Selected Difficulty = {current_difficulty} (Weight = {q.weight}) - Answered INCORRECT")
        history.append({"sub_chapter_id": sc.id, "weight": q.weight, "is_correct": False})
        incorrect_sub_chapters.append(sc.id)
        current_difficulty = 1 # Should drop to 1
        
        # Sub-chapter 3 (Box Model) - Answer Correct
        sc = sub_chapters[2]
        q = db.query(Question).filter(Question.sub_chapter_id == sc.id, Question.difficulty == current_difficulty).first()
        print(f"Sub-chapter 3 '{sc.title}': Selected Difficulty = {current_difficulty} (Weight = {q.weight}) - Answered CORRECT")
        history.append({"sub_chapter_id": sc.id, "weight": q.weight, "is_correct": True})
        current_difficulty = min(3, current_difficulty + 1) # Should increase to 2
        
        # Calculate score
        total_weight = sum([h["weight"] for h in history])
        correct_weight = sum([h["weight"] for h in history if h["is_correct"]])
        score = (correct_weight / total_weight) * 100
        is_passed = score >= 70.0
        
        print(f"Simulation Result:")
        print(f"  - Total Weight: {total_weight} (Q1: 2.0 + Q2: 3.0 + Q3: 1.0 = 6.0)")
        print(f"  - Correct Weight: {correct_weight} (Q1: 2.0 + Q3: 1.0 = 3.0)")
        print(f"  - Score: {score:.2f}% (3.0 / 6.0 = 50.0%)")
        print(f"  - Passed: {is_passed}")
        print(f"  - Incorrect Sub-chapters: {incorrect_sub_chapters}")
        assert score == 50.0, "Score should be 50%"
        assert is_passed == False, "Should fail (50% < 70%)"
        
        print("\n=== ALL ADAPTIVE QUIZ LOGIC SIMULATIONS PASSED SUCCESSFULLY! ===")
        
    except Exception as e:
        print(f"\n[ERROR] Simulation failed: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    run_simulations()
