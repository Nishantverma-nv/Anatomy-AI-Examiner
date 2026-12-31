
import os
import time
import random
from datetime import datetime

from dotenv import load_dotenv
from google import genai
from google.genai import types
from fastapi import FastAPI, HTTPException, Query, UploadFile, File
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field


app = FastAPI()

# -----------------------------
# GEMINI CONFIGURATION
# -----------------------------

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")

MODEL_NAME = "gemini-3.5-flash-lite"

client = genai.Client(
    api_key=api_key,
    http_options=types.HttpOptions(
        timeout=30000,
        retry_options=types.HttpRetryOptions(attempts=1)
    )
)


# -----------------------------
# EVALUATION FORMAT
# -----------------------------

class EvaluationResult(BaseModel):
    marks: float = Field(ge=0, le=5)
    feedback: str
    missing_points: list[str]
    suggestions: str


class EvaluationRequest(BaseModel):
    question_id: int
    answer: str

# -----------------------------
# DIAGRAM EVALUATION FORMAT
# -----------------------------

class DiagramEvaluationResult(BaseModel):
    marks: float = Field(ge=0, le=10)
    feedback: str
    correct_labels: list[str]
    incorrect_labels: list[str]
    missing_labels: list[str]
    suggestions: str

# -----------------------------
# QUESTION BANK
# -----------------------------

question_bank = [

    # HUMAN HEART

    {
        "id": 1, "topic": "Human Heart", "difficulty": "Easy",
        "question": "What is the main function of the human heart?",
        "answer": "The heart pumps blood throughout the body, supplying oxygen and nutrients and helping remove waste products."
    },
    {
        "id": 2, "topic": "Human Heart", "difficulty": "Easy",
        "question": "How many chambers are present in the human heart?",
        "answer": "The human heart has four chambers: right atrium, left atrium, right ventricle and left ventricle."
    },
    {
        "id": 3, "topic": "Human Heart", "difficulty": "Easy",
        "question": "What is the function of heart valves?",
        "answer": "Heart valves maintain one-way blood flow and prevent the backward flow of blood."
    },
    {
        "id": 4, "topic": "Human Heart", "difficulty": "Easy",
        "question": "Where is the human heart located?",
        "answer": "The heart is located in the thoracic cavity, in the mediastinum between the lungs, behind the sternum and slightly toward the left."
    },
    {
        "id": 5, "topic": "Human Heart", "difficulty": "Easy",
        "question": "What is the covering around the heart called?",
        "answer": "The heart is enclosed by the pericardium, a protective covering consisting of fibrous and serous layers."
    },
    {
        "id": 6, "topic": "Human Heart", "difficulty": "Easy",
        "question": "Which chamber pumps blood to the lungs?",
        "answer": "The right ventricle pumps deoxygenated blood to the lungs through the pulmonary artery."
    },
    {
        "id": 7, "topic": "Human Heart", "difficulty": "Medium",
        "question": "Explain the pathway of blood through the heart.",
        "answer": "Deoxygenated blood enters the right atrium through the venae cavae, passes through the tricuspid valve to the right ventricle, and travels through the pulmonary artery to the lungs. Oxygenated blood returns through pulmonary veins to the left atrium, passes through the mitral valve to the left ventricle, and is pumped through the aorta to the body."
    },
    {
        "id": 8, "topic": "Human Heart", "difficulty": "Medium",
        "question": "What are the four valves of the human heart?",
        "answer": "The four valves are the tricuspid, pulmonary, mitral and aortic valves."
    },
    {
        "id": 9, "topic": "Human Heart", "difficulty": "Medium",
        "question": "What is the difference between arteries and veins?",
        "answer": "Arteries carry blood away from the heart and generally have thick elastic walls. Veins carry blood toward the heart and generally have thinner walls and a larger lumen."
    },
    {
        "id": 10, "topic": "Human Heart", "difficulty": "Medium",
        "question": "What is the function of the sinoatrial node?",
        "answer": "The SA node is the natural pacemaker of the heart. It generates electrical impulses that initiate each heartbeat."
    },
    {
        "id": 11, "topic": "Human Heart", "difficulty": "Medium",
        "question": "What is the function of the coronary arteries?",
        "answer": "Coronary arteries supply oxygenated blood and nutrients to the heart muscle, allowing it to function and contract properly."
    },
    {
        "id": 12, "topic": "Human Heart", "difficulty": "Medium",
        "question": "What is the difference between pulmonary and systemic circulation?",
        "answer": "Pulmonary circulation carries blood between the heart and lungs. Systemic circulation carries blood between the heart and the rest of the body."
    },
    {
        "id": 13, "topic": "Human Heart", "difficulty": "Hard",
        "question": "Explain the cardiac cycle.",
        "answer": "The cardiac cycle is the sequence of events in one heartbeat. It includes atrial systole, ventricular systole and diastole."
    },
    {
        "id": 14, "topic": "Human Heart", "difficulty": "Hard",
        "question": "Explain the conducting system of the heart.",
        "answer": "The conducting system consists of the SA node, AV node, bundle of His, bundle branches and Purkinje fibres. Electrical impulses travel through these structures to coordinate heart contractions."
    },
    {
        "id": 15, "topic": "Human Heart", "difficulty": "Hard",
        "question": "Why is the wall of the left ventricle thicker than the right ventricle?",
        "answer": "The left ventricle has a thicker muscular wall because it must generate higher pressure to pump blood throughout the body. The right ventricle pumps blood only to the lungs."
    },
    {
        "id": 16, "topic": "Human Heart", "difficulty": "Hard",
        "question": "What is the significance of the atrioventricular node?",
        "answer": "The AV node briefly delays electrical impulses from the atria, allowing the ventricles time to fill before contracting."
    },
    {
        "id": 17, "topic": "Human Heart", "difficulty": "Hard",
        "question": "What is cardiac output and how is it calculated?",
        "answer": "Cardiac output is the volume of blood pumped by one ventricle per minute. It is calculated as heart rate multiplied by stroke volume."
    },
    {
        "id": 18, "topic": "Human Heart", "difficulty": "Hard",
        "question": "What is the role of the interventricular septum?",
        "answer": "The interventricular septum separates the right and left ventricles and helps prevent mixing of their blood."
    },

    # HUMAN BRAIN

    {
        "id": 19, "topic": "Human Brain", "difficulty": "Easy",
        "question": "What is the main function of the brain?",
        "answer": "The brain controls and coordinates body activities, processes sensory information and supports thinking, memory and movement."
    },
    {
        "id": 20, "topic": "Human Brain", "difficulty": "Easy",
        "question": "What protects the brain?",
        "answer": "The skull, meninges and cerebrospinal fluid protect the brain."
    },
    {
        "id": 21, "topic": "Human Brain", "difficulty": "Medium",
        "question": "Name the three major parts of the brain.",
        "answer": "The three major parts are the cerebrum, cerebellum and brainstem."
    },
    {
        "id": 22, "topic": "Human Brain", "difficulty": "Medium",
        "question": "What is the function of the cerebellum?",
        "answer": "The cerebellum helps coordinate voluntary movements, balance and posture."
    },
    {
        "id": 23, "topic": "Human Brain", "difficulty": "Hard",
        "question": "Explain the role of the hypothalamus.",
        "answer": "The hypothalamus helps regulate body temperature, hunger, thirst, sleep and endocrine activity through its control of the pituitary gland."
    },
    {
        "id": 24, "topic": "Human Brain", "difficulty": "Hard",
        "question": "What are the functions of the frontal lobe?",
        "answer": "The frontal lobe is involved in planning, decision-making, voluntary movement, problem-solving and aspects of speech and behaviour."
    },

    # RESPIRATORY SYSTEM

    {
        "id": 25, "topic": "Respiratory System", "difficulty": "Easy",
        "question": "What is the main function of the respiratory system?",
        "answer": "The respiratory system exchanges oxygen and carbon dioxide between the body and the environment."
    },
    {
        "id": 26, "topic": "Respiratory System", "difficulty": "Easy",
        "question": "What are the main organs of respiration?",
        "answer": "The respiratory system includes the nose, pharynx, larynx, trachea, bronchi and lungs."
    },
    {
        "id": 27, "topic": "Respiratory System", "difficulty": "Medium",
        "question": "What is the function of the alveoli?",
        "answer": "Alveoli are tiny air sacs where oxygen and carbon dioxide are exchanged between air and blood."
    },
    {
        "id": 28, "topic": "Respiratory System", "difficulty": "Medium",
        "question": "What is the role of the diaphragm in breathing?",
        "answer": "During inspiration the diaphragm contracts and moves downward, increasing thoracic volume. During quiet expiration it relaxes and moves upward."
    },
    {
        "id": 29, "topic": "Respiratory System", "difficulty": "Hard",
        "question": "Explain the mechanism of inspiration.",
        "answer": "During inspiration, the diaphragm contracts and external intercostal muscles elevate the ribs. Thoracic volume increases, intrapulmonary pressure decreases and air enters the lungs."
    },
    {
        "id": 30, "topic": "Respiratory System", "difficulty": "Hard",
        "question": "How does gas exchange occur in the alveoli?",
        "answer": "Oxygen diffuses from alveolar air into pulmonary capillary blood, while carbon dioxide diffuses from blood into the alveoli, following their partial pressure gradients."
    },

    # DIGESTIVE SYSTEM

    {
        "id": 31, "topic": "Digestive System", "difficulty": "Easy",
        "question": "What is the main function of the digestive system?",
        "answer": "The digestive system breaks food into smaller substances, absorbs nutrients and eliminates undigested waste."
    },
    {
        "id": 32, "topic": "Digestive System", "difficulty": "Easy",
        "question": "Where does digestion begin?",
        "answer": "Digestion begins in the mouth, where food is mechanically broken down and salivary enzymes begin carbohydrate digestion."
    },
    {
        "id": 33, "topic": "Digestive System", "difficulty": "Medium",
        "question": "What is the function of the stomach?",
        "answer": "The stomach stores and mixes food with gastric juice. Acid and enzymes begin protein digestion and help form chyme."
    },
    {
        "id": 34, "topic": "Digestive System", "difficulty": "Medium",
        "question": "What is the function of the small intestine?",
        "answer": "The small intestine completes much of chemical digestion and absorbs most nutrients through its specialised lining."
    },
    {
        "id": 35, "topic": "Digestive System", "difficulty": "Hard",
        "question": "Explain the role of the liver in digestion.",
        "answer": "The liver produces bile, which helps emulsify fats. It also processes absorbed nutrients and performs many metabolic functions."
    },
    {
        "id": 36, "topic": "Digestive System", "difficulty": "Hard",
        "question": "What is the role of pancreatic juice in digestion?",
        "answer": "Pancreatic juice contains enzymes that digest carbohydrates, proteins and fats, as well as bicarbonate that helps neutralise acidic chyme in the small intestine."
    }
]


# -----------------------------
# PERFORMANCE HISTORY
# -----------------------------

evaluation_history = []


# -----------------------------
# GET AVAILABLE TOPICS
# -----------------------------

@app.get("/topics")
def get_topics():

    return {
        "topics": [
            "Human Heart",
            "Human Brain",
            "Respiratory System",
            "Digestive System"
        ],
        "difficulties": [
            "Easy",
            "Medium",
            "Hard",
            "All"
        ]
    }


# -----------------------------
# GET RANDOM QUESTION
# -----------------------------

@app.get("/question")
def get_question(
    topic: str = Query("Human Heart"),
    difficulty: str = Query("All")
):

    valid_topics = [
        "Human Heart",
        "Human Brain",
        "Respiratory System",
        "Digestive System"
    ]

    valid_difficulties = ["Easy", "Medium", "Hard", "All"]

    if topic not in valid_topics:
        raise HTTPException(
            status_code=400,
            detail="Invalid topic selected."
        )

    if difficulty not in valid_difficulties:
        raise HTTPException(
            status_code=400,
            detail="Invalid difficulty selected."
        )

    available_questions = [
        q for q in question_bank
        if q["topic"] == topic
        and (
            difficulty == "All"
            or q["difficulty"] == difficulty
        )
    ]

    if not available_questions:
        raise HTTPException(
            status_code=404,
            detail="No questions available for this selection."
        )

    selected = random.choice(available_questions)

    return {
        "id": selected["id"],
        "topic": selected["topic"],
        "difficulty": selected["difficulty"],
        "question": selected["question"],
        "marks": 5
    }


# -----------------------------
# RECEIVE ANSWER
# -----------------------------

@app.post("/answer")
def submit_answer(student: dict):

    return {
        "message": "Answer received successfully!",
        "your_answer": student.get("answer", "")
    }


# -----------------------------
# AI EVALUATION
# -----------------------------

@app.post("/evaluate")
def evaluate_answer(student: EvaluationRequest):

    selected = next(
        (
            q for q in question_bank
            if q["id"] == student.question_id
        ),
        None
    )

    if selected is None:
        raise HTTPException(
            status_code=404,
            detail="Invalid question ID."
        )

    if not student.answer.strip():
        raise HTTPException(
            status_code=400,
            detail="Please provide an answer."
        )

    prompt = f"""
You are an experienced human anatomy viva examiner.

TOPIC:
{selected["topic"]}

QUESTION:
{selected["question"]}

DIFFICULTY:
{selected["difficulty"]}

REFERENCE ANSWER:
{selected["answer"]}

STUDENT ANSWER:
{student.answer}

Evaluate the student's answer out of 5 marks.

Rules:
1. Award marks based on scientific accuracy.
2. Accept scientifically correct alternative wording.
3. Deduct marks for incorrect information.
4. Identify important missing concepts.
5. Keep feedback concise and understandable.
6. Give one practical improvement suggestion.
7. Do not give full marks to incomplete answers.

Return the evaluation in the required JSON format.
"""

    start_time = time.time()

    try:

        print("Sending request to Gemini...")

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=EvaluationResult,
                max_output_tokens=200
            )
        )

        if response.parsed is not None:

            evaluation = EvaluationResult.model_validate(
                response.parsed
            )

        elif response.text:

            evaluation = EvaluationResult.model_validate_json(
                response.text
            )

        else:
            raise ValueError("Gemini returned an empty response.")

        elapsed = round(time.time() - start_time, 2)

        evaluation_history.append({
            "question_id": selected["id"],
            "topic": selected["topic"],
            "question": selected["question"],
            "difficulty": selected["difficulty"],
            "marks": evaluation.marks,
            "total_marks": 5,
            "timestamp": datetime.now().isoformat(timespec="seconds")
        })

        print("Evaluation successful!")
        print("Evaluation time:", elapsed, "seconds")

        return {
            "evaluation": evaluation.model_dump(),
            "time_taken": elapsed
        }

    except Exception as error:

        print("EVALUATION ERROR:", repr(error))

        raise HTTPException(
            status_code=502,
            detail="Gemini evaluation failed. Please try again."
        )


# -----------------------------
# DIAGRAM IMAGE EVALUATION
# -----------------------------

@app.post("/evaluate-diagram")
async def evaluate_diagram(
    image: UploadFile = File(...)
):

    # Accept only supported image formats
    allowed_types = [
        "image/jpeg",
        "image/png",
        "image/webp"
    ]

    if image.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Please upload a JPG, PNG or WEBP image."
        )

    # Read uploaded image
    image_bytes = await image.read()

    # Limit image size to 10 MB
    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded image is empty."
        )

    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="Image size must be less than 10 MB."
        )

    # Expected structures for a human heart diagram
    expected_labels = [
        "Right atrium",
        "Left atrium",
        "Right ventricle",
        "Left ventricle",
        "Aorta",
        "Pulmonary artery",
        "Pulmonary veins",
        "Superior vena cava",
        "Inferior vena cava",
        "Tricuspid valve",
        "Mitral valve",
        "Pulmonary valve",
        "Aortic valve",
        "Interventricular septum"
    ]

    prompt = f"""
You are an expert human anatomy examiner.

Your task is to evaluate a student's labelled HUMAN HEART
anatomical diagram.

EXPECTED ANATOMICAL STRUCTURES:
{expected_labels}

Examine the uploaded image carefully.

EVALUATION RULES:

1. Read all visible labels in the diagram.
2. Inspect the arrow or pointer associated with each label.
3. Check whether each label identifies the correct anatomical
   structure and whether its pointer reaches the correct structure.
4. A correctly spelled label pointing to the wrong structure
   must be marked incorrect.
5. Identify important expected structures that are missing.
6. Do not assume a label is correct merely because its text
   is anatomically valid.
7. If an arrow or pointer is unclear, mention this in feedback
   instead of pretending its location is certain.
8. Ignore structures that are not reasonably expected to be
   labelled in this particular diagram.
9. Award marks out of 10 based on anatomical accuracy,
   correct label placement and completeness.
10. Do not award full marks if important labels are missing
    or incorrectly placed.

Return:
- marks out of 10
- overall feedback
- correct labels
- incorrect labels, explaining the error
- missing labels
- practical suggestions for improvement

Return the result in the required JSON format.
"""

    try:

        print("Sending diagram to Gemini...")

        image_part = types.Part.from_bytes(
            data=image_bytes,
            mime_type=image.content_type
        )

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[prompt, image_part],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=DiagramEvaluationResult,
                max_output_tokens=700
            )
        )

        if response.parsed is not None:

            evaluation = DiagramEvaluationResult.model_validate(
                response.parsed
            )

        elif response.text:

            evaluation = DiagramEvaluationResult.model_validate_json(
                response.text
            )

        else:
            raise ValueError(
                "Gemini returned an empty diagram evaluation."
            )

        print("Diagram evaluation successful!")

        return {
            "filename": image.filename,
            "evaluation": evaluation.model_dump()
        }

    except Exception as error:

        print("DIAGRAM EVALUATION ERROR:", repr(error))

        raise HTTPException(
            status_code=502,
            detail="Diagram evaluation failed. Please try again."
        )



# -----------------------------
# PERFORMANCE STATISTICS
# -----------------------------

@app.get("/stats")
def get_stats():

    total_attempts = len(evaluation_history)

    if total_attempts == 0:

        return {
            "total_attempts": 0,
            "total_marks": 0,
            "total_possible_marks": 0,
            "average_score": 0,
            "highest_score": 0,
            "history": []
        }

    marks = [
        record["marks"]
        for record in evaluation_history
    ]

    total_marks = round(sum(marks), 2)

    return {
        "total_attempts": total_attempts,
        "total_marks": total_marks,
        "total_possible_marks": total_attempts * 5,
        "average_score": round(total_marks / total_attempts, 2),
        "highest_score": max(marks),
        "history": evaluation_history
    }


# -----------------------------
# SERVE FRONTEND
# -----------------------------

app.mount(
    "/",
    StaticFiles(directory="frontend", html=True),
    name="frontend"
)
