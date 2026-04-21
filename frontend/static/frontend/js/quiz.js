/**
 * Quiz page interactivity.
 *
 * Drives the quiz loop: load item → select answer → submit → feedback → repeat.
 */

// Current quiz state
let currentState = {
    sessionId: null,
    interactionId: null,
    itemType: null,
    question: null,
    choices: [],
    correctAnswer: null,
    hintLevel: 0,
    isHintLoading: false,
    questionCount: 0,
};

// AbortController for any in-flight hint fetch
let hintAbortController = null;

// ── DOM References ────────────────────────────────────────────────────
const quizLoading = document.getElementById('quiz-loading');
const quizQuestion = document.getElementById('quiz-question');
const quizFeedback = document.getElementById('quiz-feedback');
const quizComplete = document.getElementById('quiz-complete');

const questionText = document.getElementById('question-text');
const choicesContainer = document.getElementById('choices-container');
const quizCategory = document.getElementById('quiz-category');
const quizCount = document.getElementById('quiz-count');
const hintArea = document.getElementById('hint-area');
const hintText = document.getElementById('hint-text');
const hintBtn = document.getElementById('hint-btn');

const feedbackIcon = document.getElementById('feedback-icon');
const feedbackTitle = document.getElementById('feedback-title');
const feedbackDetail = document.getElementById('feedback-detail');
const masteryFill = document.getElementById('mastery-fill');
const masteryValue = document.getElementById('mastery-value');

const completeMessage = document.getElementById('complete-message');


// ── CSRF Token ────────────────────────────────────────────────────────
function getCsrfToken() {
    const cookie = document.cookie
        .split('; ')
        .find(row => row.startsWith('csrftoken='));
    return cookie ? cookie.split('=')[1] : '';
}


// ── State Switching ───────────────────────────────────────────────────
function showState(state) {
    [quizLoading, quizQuestion, quizFeedback, quizComplete].forEach(el => {
        el.style.display = 'none';
    });
    state.style.display = 'block';
}


// ── Load Next Item ────────────────────────────────────────────────────
async function loadNextItem() {
    showState(quizLoading);
    currentState.hintLevel = 0;
    currentState.isHintLoading = false;
    hintArea.style.display = 'none';
    hintText.textContent = '';

    // Pass the last interaction ID so the engine picks a different type
    const excludeParam = currentState.interactionId
        ? `?exclude_id=${currentState.interactionId}`
        : '';

    try {
        const response = await fetch(`/tutor/next/${excludeParam}`);
        const data = await response.json();

        if (data.complete) {
            completeMessage.textContent = data.message;
            showState(quizComplete);
            return;
        }

        currentState.sessionId = data.session_id;
        currentState.interactionId = data.interaction_id;
        currentState.itemType = data.item_type;
        currentState.question = data.question;
        currentState.choices = data.choices;
        currentState.questionCount++;

        renderQuestion();
    } catch (err) {
        console.error('Failed to load next item:', err);
        questionText.textContent = 'Failed to load question. Please refresh.';
        showState(quizQuestion);
    }
}


// ── Render Question ───────────────────────────────────────────────────
function renderQuestion() {
    // Reset hint UI for the new question
    hintBtn.disabled = false;
    hintBtn.textContent = '💡 Hint';
    console.log(hintBtn.textContent);
    hintArea.style.display = 'none';
    hintText.textContent = '';

    questionText.textContent = currentState.question;
    quizCount.textContent = `Question #${currentState.questionCount}`;

    // Format category label
    const categoryLabels = {
        multiple_choice: 'Multiple Choice',
        classification: 'Classification',
        reverse: 'Reverse',
    };
    quizCategory.textContent = categoryLabels[currentState.itemType] || currentState.itemType;

    // Build choice buttons
    choicesContainer.innerHTML = '';
    currentState.choices.forEach(choice => {
        const btn = document.createElement('button');
        btn.className = 'choice-btn';
        btn.textContent = choice;
        btn.addEventListener('click', () => submitAnswer(choice));
        choicesContainer.appendChild(btn);
    });

    showState(quizQuestion);
}


// ── Submit Answer ─────────────────────────────────────────────────────
async function submitAnswer(answer) {
    // Disable all choice buttons
    const buttons = choicesContainer.querySelectorAll('.choice-btn');
    buttons.forEach(btn => btn.disabled = true);

    try {
        const response = await fetch('/tutor/submit/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCsrfToken(),
            },
            body: JSON.stringify({
                session_id: currentState.sessionId,
                interaction_id: currentState.interactionId,
                answer: answer,
                item_type: currentState.itemType,
                question: currentState.question,
            }),
        });

        const data = await response.json();
        showFeedback(data, answer);
    } catch (err) {
        console.error('Failed to submit answer:', err);
    }
    currentState.hintLevel = 0;
}


// ── Show Feedback ─────────────────────────────────────────────────────
function showFeedback(data, userAnswer) {
    // Abort any in-flight hint request so its callback can't corrupt state
    if (hintAbortController) {
        hintAbortController.abort();
        hintAbortController = null;
    }
    currentState.isHintLoading = false;

    if (data.is_correct) {
        feedbackIcon.textContent = '✅';
        feedbackTitle.textContent = 'Correct!';
        feedbackDetail.textContent = '';
    } else {
        feedbackIcon.textContent = '❌';
        feedbackTitle.textContent = 'Not quite.';
        feedbackDetail.textContent = `The correct answer was: ${data.correct_answer}`;
    }

    // Update mastery bar
    const percent = Math.round(data.mastery * 100);
    masteryFill.style.width = `${percent}%`;
    masteryValue.textContent = `${percent}%`;

    showState(quizFeedback);
}


// ── Request Hint ──────────────────────────────────────────────────────
async function requestHint() {
    if (currentState.isHintLoading) return;

    const prevLevel = currentState.hintLevel;
    currentState.hintLevel = Math.min(currentState.hintLevel + 1, 3);
    currentState.isHintLoading = true;

    // Create a fresh AbortController for this fetch
    hintAbortController = new AbortController();
    const { signal } = hintAbortController;

    // Show loading state on the button
    hintBtn.disabled = true;
    const originalLabel = hintBtn.textContent.trim();
    hintBtn.innerHTML = '<span class="hint-spinner"></span> Loading hint...';

    hintArea.style.display = 'block';
    hintText.textContent = 'Working on a helpful hint...';

    try {
        const response = await fetch(
            `/tutor/hint/?interaction_id=${currentState.interactionId}&level=${currentState.hintLevel}`,
            { signal }
        );
        const data = await response.json();

        hintText.textContent = data.hint;
        hintArea.style.display = 'block';

        // Update hint button label and state
        if (currentState.hintLevel >= 3) {
            hintBtn.disabled = true;
            hintBtn.textContent = '💡 No more hints';
        } else {
            hintBtn.disabled = false;
            hintBtn.textContent = `💡 Stronger Hint (${currentState.hintLevel}/3)`;
        }
    } catch (err) {
        if (err.name === 'AbortError') {
            // Request was cancelled because user answered — silently ignore
            return;
        }
        console.error('Failed to get hint:', err);
        hintText.textContent = 'Sorry, I couldn\'t generate a hint right now.';
        currentState.hintLevel = prevLevel;
        hintBtn.disabled = false;
        hintBtn.textContent = originalLabel;
    } finally {
        if (!signal.aborted) {
            currentState.isHintLoading = false;
            hintAbortController = null;
        }
    }
}


// ── Initialize ────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', loadNextItem);
