
let currentQuestionId = null;
let recognition = null;
let isRecording = false;
let previewObjectURL = null;


// -----------------------------
// GET VIVA QUESTION
// -----------------------------

async function getQuestion() {

    const topic = document.getElementById("topicSelect").value;
    const difficulty = document.getElementById("difficultySelect").value;

    const questionElement = document.getElementById("question");
    const difficultyElement = document.getElementById("difficulty");
    const topicBadge = document.getElementById("topicBadge");
    const resultElement = document.getElementById("result");
    const questionButton = document.getElementById("questionButton");

    questionButton.disabled = true;
    questionElement.textContent = "Loading question...";
    resultElement.style.display = "none";

    try {

        const url = `/question?topic=${encodeURIComponent(topic)}&difficulty=${encodeURIComponent(difficulty)}`;

        const response = await fetch(url);
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Could not get question.");
        }

        currentQuestionId = data.id;

        questionElement.textContent = data.question;
        difficultyElement.textContent = data.difficulty;
        topicBadge.textContent = data.topic;

        difficultyElement.className = "difficulty-badge";

        difficultyElement.classList.add(
            "difficulty-" + data.difficulty.toLowerCase()
        );

        document.getElementById("answer").value = "";

    } catch (error) {

        questionElement.textContent = error.message;
        console.error(error);

    } finally {

        questionButton.disabled = false;

    }
}


// -----------------------------
// SAFE TEXT DISPLAY
// -----------------------------

function escapeHTML(value) {

    return String(value ?? "").replace(/[&<>"']/g, character => {

        const entities = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        };

        return entities[character];

    });
}


// -----------------------------
// DISPLAY AI EVALUATION
// -----------------------------

function displayEvaluation(data) {

    const resultElement = document.getElementById("result");
    const evaluation = data.evaluation;

    const missingPoints = evaluation.missing_points || [];

    resultElement.innerHTML = `

        <h3>AI Evaluation Result</h3>

        <div class="score">
            ${evaluation.marks}/5
        </div>

        <p>
            <strong>Feedback:</strong>
            ${escapeHTML(evaluation.feedback)}
        </p>

        <p><strong>Missing Points:</strong></p>

        ${
            missingPoints.length > 0
            ? `<ul>
                ${missingPoints.map(point =>
                    `<li>${escapeHTML(point)}</li>`
                ).join("")}
               </ul>`
            : "<p>No major points missing.</p>"
        }

        <p>
            <strong>Suggestion:</strong>
            ${escapeHTML(evaluation.suggestions)}
        </p>

        <p class="status-text">
            Evaluation completed in ${escapeHTML(data.time_taken)} seconds.
        </p>

    `;

    resultElement.style.display = "block";
}


// -----------------------------
// SUBMIT ANSWER
// -----------------------------

async function submitAnswer() {

    const answer = document.getElementById("answer").value.trim();

    const resultElement = document.getElementById("result");
    const submitButton = document.getElementById("submitButton");

    if (currentQuestionId === null) {
        alert("Please get a viva question first.");
        return;
    }

    if (!answer) {
        alert("Please enter or speak your answer.");
        return;
    }

    submitButton.disabled = true;

    resultElement.style.display = "block";

    resultElement.innerHTML = `
        <div class="loading">
            <div class="spinner"></div>
            AI is evaluating your answer...
        </div>
    `;

    const controller = new AbortController();

    const timeout = setTimeout(() => controller.abort(), 60000);

    try {

        const response = await fetch("/evaluate", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                question_id: currentQuestionId,
                answer: answer
            }),
            signal: controller.signal
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "AI evaluation failed.");
        }

        displayEvaluation(data);

        await loadStats();

    } catch (error) {

        resultElement.innerHTML = `
            <h3>Evaluation Error</h3>
            <p>${escapeHTML(
                error.name === "AbortError"
                ? "Evaluation took too long. Please try again."
                : error.message
            )}</p>
        `;

        resultElement.style.display = "block";

    } finally {

        clearTimeout(timeout);
        submitButton.disabled = false;

    }
}


// -----------------------------
// MICROPHONE
// -----------------------------

function toggleRecording() {

    const SpeechRecognition =
        window.SpeechRecognition ||
        window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        alert("Speech recognition is not supported in this browser.");
        return;
    }

    if (isRecording && recognition) {
        recognition.stop();
        return;
    }

    recognition = new SpeechRecognition();

    recognition.lang = "en-IN";
    recognition.continuous = true;
    recognition.interimResults = false;

    const answerElement = document.getElementById("answer");
    const micButton = document.getElementById("micButton");
    const micStatus = document.getElementById("micStatus");

    recognition.onstart = function () {

        isRecording = true;
        micButton.textContent = "⏹ Stop Recording";
        micStatus.textContent = "Listening... Speak now.";

    };

    recognition.onresult = function (event) {

        let transcript = "";

        for (
            let i = event.resultIndex;
            i < event.results.length;
            i++
        ) {

            transcript += event.results[i][0].transcript + " ";

        }

        answerElement.value +=
            (answerElement.value.trim() ? " " : "") +
            transcript.trim();

    };

    recognition.onerror = function (event) {

        micStatus.textContent = "Microphone error: " + event.error;

    };

    recognition.onend = function () {

        isRecording = false;
        micButton.textContent = "🎤 Speak Answer";
        micStatus.textContent = "Microphone is ready.";

    };

    recognition.start();

}


// -----------------------------
// DIAGRAM IMAGE PREVIEW
// -----------------------------

function previewDiagram() {

    const input = document.getElementById("diagramImage");
    const preview = document.getElementById("diagramPreview");
    const previewImage = document.getElementById("previewImage");
    const diagramResult = document.getElementById("diagramResult");

    const file = input.files[0];

    diagramResult.style.display = "none";

    if (!file) {

        preview.style.display = "none";
        previewImage.removeAttribute("src");

        return;

    }

    const allowedTypes = [
        "image/jpeg",
        "image/png",
        "image/webp"
    ];

    if (!allowedTypes.includes(file.type)) {

        alert("Please select a JPG, PNG or WEBP image.");

        input.value = "";
        preview.style.display = "none";
        previewImage.removeAttribute("src");

        return;

    }

    if (file.size > 10 * 1024 * 1024) {

        alert("Image must be smaller than 10 MB.");

        input.value = "";
        preview.style.display = "none";
        previewImage.removeAttribute("src");

        return;

    }

    if (previewObjectURL) {
        URL.revokeObjectURL(previewObjectURL);
    }

    previewObjectURL = URL.createObjectURL(file);

    previewImage.src = previewObjectURL;

    preview.style.display = "block";

}


// -----------------------------
// DISPLAY DIAGRAM EVALUATION
// -----------------------------

function displayDiagramEvaluation(data) {

    const result = document.getElementById("diagramResult");
    const evaluation = data.evaluation;

    const createList = (items) => {

        if (!items || items.length === 0) {
            return "<li>None identified.</li>";
        }

        return items.map(item =>
            `<li>${escapeHTML(item)}</li>`
        ).join("");

    };

    result.innerHTML = `

        <h3>Diagram Evaluation Result</h3>

        <div class="score">
            ${escapeHTML(evaluation.marks)}/10
        </div>

        <p>
            <strong>Feedback:</strong>
            ${escapeHTML(evaluation.feedback)}
        </p>

        <h4>Correct Labels</h4>

        <ul class="correct-labels">
            ${createList(evaluation.correct_labels)}
        </ul>

        <h4>Incorrect Labels</h4>

        <ul class="incorrect-labels">
            ${createList(evaluation.incorrect_labels)}
        </ul>

        <h4>Missing Labels</h4>

        <ul class="missing-labels">
            ${createList(evaluation.missing_labels)}
        </ul>

        <p>
            <strong>Suggestions:</strong>
            ${escapeHTML(evaluation.suggestions)}
        </p>

    `;

    result.style.display = "block";

}


// -----------------------------
// SUBMIT DIAGRAM
// -----------------------------

async function submitDiagram() {

    const input = document.getElementById("diagramImage");
    const button = document.getElementById("diagramSubmitButton");
    const result = document.getElementById("diagramResult");

    const file = input.files[0];

    if (!file) {
        alert("Please upload a heart diagram first.");
        return;
    }

    const formData = new FormData();

    formData.append("image", file);

    button.disabled = true;

    result.style.display = "block";

    result.innerHTML = `
        <div class="loading">
            <div class="spinner"></div>
            Gemini is examining your diagram...
        </div>
    `;

    const controller = new AbortController();

    const timeout = setTimeout(
        () => controller.abort(),
        90000
    );

    try {

        const response = await fetch("/evaluate-diagram", {
            method: "POST",
            body: formData,
            signal: controller.signal
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Diagram evaluation failed.");
        }

        displayDiagramEvaluation(data);

    } catch (error) {

        result.innerHTML = `
            <h3>Diagram Evaluation Error</h3>

            <p>${escapeHTML(
                error.name === "AbortError"
                ? "Evaluation took too long. Please try again."
                : error.message
            )}</p>
        `;

        result.style.display = "block";

    } finally {

        clearTimeout(timeout);
        button.disabled = false;

    }

}


// -----------------------------
// PERFORMANCE DASHBOARD
// -----------------------------

async function loadStats() {

    try {

        const response = await fetch("/stats");

        if (!response.ok) {
            throw new Error("Could not load statistics.");
        }

        const stats = await response.json();

        document.getElementById("totalAttempts").textContent =
            stats.total_attempts;

        document.getElementById("totalMarks").textContent =
            stats.total_marks;

        document.getElementById("averageScore").textContent =
            stats.average_score + "/5";

        document.getElementById("highestScore").textContent =
            stats.highest_score + "/5";

        displayHistory(stats.history);

    } catch (error) {

        console.error("Dashboard error:", error);

        document.getElementById("history").innerHTML =
            '<p class="empty-message">Unable to load performance data.</p>';

    }

}


// -----------------------------
// EVALUATION HISTORY
// -----------------------------

function displayHistory(history) {

    const historyElement = document.getElementById("history");

    if (!history || history.length === 0) {

        historyElement.innerHTML = `
            <p class="empty-message">
                No evaluations yet.
            </p>
        `;

        return;

    }

    historyElement.innerHTML = history
        .slice()
        .reverse()
        .map(record => {

            const date = new Date(record.timestamp).toLocaleString();

            return `
                <div class="history-item">

                    <div>

                        <p class="history-question">
                            ${escapeHTML(record.question)}
                        </p>

                        <p class="history-details">
                            ${escapeHTML(record.topic || "Anatomy")}
                            |
                            ${escapeHTML(record.difficulty)}
                            |
                            ${escapeHTML(date)}
                        </p>

                    </div>

                    <div class="history-score">
                        ${escapeHTML(record.marks)}/5
                    </div>

                </div>
            `;

        }).join("");

}


// -----------------------------
// PAGE INITIALIZATION
// -----------------------------

document.addEventListener("DOMContentLoaded", function () {

    loadStats();

});
