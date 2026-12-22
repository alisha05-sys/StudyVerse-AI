
 // ==========================================
 // StudyVerse AI - Pomodoro Timer
 // Frontend + Flask/MySQL Integration
 // ==========================================

// Timer durations in seconds
const duration = {
    focus: 50 * 60,
    short_break: 10 * 60,
    long_break: 30 * 60
};

// Current timer state
let currentMode = "focus";
let remainingSeconds = duration[currentMode];
let timerInterval = null;
let isRunning = false;
let currentSessionId = null;
let isSavingSession = false;

// HTML elements
const timeDisplay = document.getElementById("time");
const statusDisplay = document.getElementById("timer-status");

const focusButton = document.getElementById("focus-mode");
const shortBreakButton = document.getElementById("short-break-mode");
const longBreakButton = document.getElementById("long-break-mode");

const startButton = document.getElementById("start-btn");
const pauseButton = document.getElementById("pause-btn");
const resetButton = document.getElementById("reset-btn");

// Display time as MM:SS
function updateDisplay() {
    const minutes = Math.floor(remainingSeconds / 60);
    const seconds = remainingSeconds % 60;

    timeDisplay.textContent =
        String(minutes).padStart(2, "0") + ":" +
        String(seconds).padStart(2, "0");
}

// Send a request to the Flask backend
async function sendRequest(url, method, body = null) {
    const options = {
        method: method,
        credentials: "same-origin",
        headers: {}
    };

    if (body !== null) {
        options.headers["Content-Type"] = "application/json";
        options.body = JSON.stringify(body);
    }

    const response = await fetch(url, options);
    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.message || "Request failed");
    }

    return data;
}

// Start timer and create a database session
async function startTimer() {
    if (isRunning || isSavingSession) {
        return;
    }

    if (remainingSeconds <= 0) {
        return;
    }

    // Don't create another database record for this active session
    if (currentSessionId !== null) {
        runCountdown();
        return;
    }

    isSavingSession = true;
    startButton.disabled = true;
    statusDisplay.textContent = "Starting your session... 🌱";

    try {
        const data = await sendRequest(
            "/pomodoro/start",
            "POST",
            { session_type: currentMode }
        );

        currentSessionId = data.session_id;
        runCountdown();

    }catch (error) {
    if (error.message === "Please login first") {
        // Temporarily allow the timer to work without browser login
        currentSessionId = null;
        runCountdown();
        statusDisplay.textContent =
            "Running locally — login needed to save progress 🌱";
    } else {
        statusDisplay.textContent = error.message;
        console.error("Pomodoro start error:", error);
    }
    }
    finally {
        isSavingSession = false;
        startButton.disabled = false;
    }
}

// Run the countdown
function runCountdown() {
    if (isRunning || remainingSeconds <= 0) {
        return;
    }

    isRunning = true;

    if (currentMode === "focus") {
        statusDisplay.textContent = "You've got this! Stay focused 🌿";
    } else {
        statusDisplay.textContent = "Enjoy your break 🌱";
    }

    timerInterval = setInterval(async function () {
        remainingSeconds--;
        updateDisplay();

        if (remainingSeconds <= 0) {
            clearInterval(timerInterval);
            timerInterval = null;
            isRunning = false;

            statusDisplay.textContent = "Session complete! Saving progress... 💚";

            await completeSession();
        }
    }, 1000);
}

// Mark the database session as completed
async function completeSession() {
    if (currentSessionId === null) {
        statusDisplay.textContent = "Session complete! Well done 💚";
        return;
    }

    const sessionId = currentSessionId;

    try {
        await sendRequest(
            `/pomodoro/complete/${sessionId}`,
            "PUT"
        );

        currentSessionId = null;
        statusDisplay.textContent = "Session saved! Well done 💚";

    } catch (error) {
        statusDisplay.textContent =
            "Session ended, but saving failed. Please check your connection.";
        console.error("Pomodoro completion error:", error);
    }
}

// Pause the countdown without deleting the session
function pauseTimer() {
    if (timerInterval !== null) {
        clearInterval(timerInterval);
        timerInterval = null;
    }

    isRunning = false;
    statusDisplay.textContent = "Timer paused. Take a breath 🌱";
}

// Reset timer and abandon the current session
function resetTimer() {
    clearInterval(timerInterval);
    timerInterval = null;
    isRunning = false;

    // The current database record remains incomplete
    currentSessionId = null;

    remainingSeconds = duration[currentMode];
    updateDisplay();

    statusDisplay.textContent = "Ready when you are 🌿";
}

// Switch between timer modes
function switchMode(mode) {
    clearInterval(timerInterval);
    timerInterval = null;
    isRunning = false;

    // The previous session remains incomplete
    currentSessionId = null;

    currentMode = mode;
    remainingSeconds = duration[currentMode];
    updateDisplay();

    if (mode === "focus") {
        statusDisplay.textContent = "Ready to focus? 🌿";
    } else if (mode === "short_break") {
        statusDisplay.textContent = "Take a little breather 🌱";
    } else {
        statusDisplay.textContent = "Time to properly unwind 🌿";
    }
}

// Connect buttons to their functions
startButton.addEventListener("click", startTimer);
pauseButton.addEventListener("click", pauseTimer);
resetButton.addEventListener("click", resetTimer);

focusButton.addEventListener("click", function () {
    switchMode("focus");
});

shortBreakButton.addEventListener("click", function () {
    switchMode("short_break");
});

longBreakButton.addEventListener("click", function () {
    switchMode("long_break");
});

// Display the initial timer
updateDisplay();
