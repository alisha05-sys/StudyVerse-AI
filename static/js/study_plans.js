const studyPlanForm = document.getElementById("studyPlanForm");

const formMessage = document.getElementById("formMessage");

const submitButton = document.querySelector(".create-plan-btn");

studyPlanForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const subject = document.getElementById("subject").value.trim();

    const exam_date = document.getElementById("exam_date").value || null;

    const current_level = document.getElementById("current_level").value;

    const daily_hours = Number(document.getElementById("daily_hours").value);

    const topics = document.getElementById("topics").value.trim();

    const goal = document.getElementById("goal").value.trim();

    const studyPlanData = {
        subject,
        exam_date,
        current_level,
        daily_hours,
        topics,
        goal
    };



    try {

        submitButton.disabled = true;
        submitButton.textContent = "Generating...";

        formMessage.textContent = "StudyVerse AI is creating your study plan...";


        const response = await fetch("/study-plans", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(studyPlanData)

        });


        const result = await response.json();


        if (response.ok) {

            formMessage.textContent =
                result.message || "Your study plan was created successfully!";

            formMessage.style.color = "#66856d";

            studyPlanForm.reset();

        } else {

            formMessage.textContent =
                result.message || result.error || "Unable to generate study plan.";

            formMessage.style.color = "#c05b5b";

        }

    }

    catch (error) {

        console.error("Error:", error);

        formMessage.textContent =
            "Something went wrong. Please try again.";

        formMessage.style.color = "#c05b5b";

    }

    finally {

        submitButton.disabled = false;
        submitButton.textContent = "Generate Study Plan";

    }
});

// Load saved study plans when page opens
document.addEventListener("DOMContentLoaded", function () {
    loadStudyPlans();
});


// Fetch study plans from Flask
async function loadStudyPlans() {

    const container = document.getElementById("studyPlansContainer");

    try {

        const response = await fetch("/study-plans");

        const result = await response.json();

        if (!response.ok) {
            container.innerHTML = "<p>Unable to load study plans.</p>";
            return;
        }

        const plans = result.study_plans;

        if (plans.length === 0) {
            container.innerHTML = "<p>No study plans created yet.</p>";
            return;
        }

        container.innerHTML = "";

        plans.forEach(function (plan) {

            const card = document.createElement("div");

            card.className = "study-plan-card";

            card.innerHTML = `
                <h3>${escapeHTML(plan.subject)}</h3>

                <p>${escapeHTML(plan.goal || "No goal specified")}</p>

                <div class="plan-details">
                    <span>Level: ${escapeHTML(plan.current_level || "N/A")}</span>
                    <span>Daily: ${plan.daily_hours ?? "N/A"} hours</span>
                </div>

                <p class="plan-date">
                    Exam Date: ${plan.exam_date || "Not specified"}
                </p>

                <button class="view-plan-btn">
                    View Study Plan
                </button>

                <button class="delete-plan-btn">
                    Delete Plan
                </button>

                <div class="generated-plan" hidden></div>
            `;

            const viewButton = card.querySelector(".view-plan-btn");
            const deleteButton = card.querySelector(".delete-plan-btn");
            const planContent = card.querySelector(".generated-plan");

            viewButton.addEventListener("click", function () {

                planContent.hidden = !planContent.hidden;

                if (!planContent.hidden) {
                    planContent.textContent =
                        plan.generated_plan || "No generated plan available.";

                    viewButton.textContent = "Hide Study Plan";
                } else {
                    viewButton.textContent = "View Study Plan";
                }

            });

            deleteButton.addEventListener("click", async function () {
                const confirmed = confirm(
                    `Are you sure you want to delete the "${plan.subject}" study plan?`
                );

                if (!confirmed) return;

                try {
                    deleteButton.disabled = true;
                    deleteButton.textContent = "Deleting...";

                    const response = await fetch(`/study-plans/${plan.id}`, {
                        method: "DELETE"
                    });

                    const result = await response.json();

                    if (response.ok) {
                        await loadStudyPlans();
                    } else {
                        alert(result.message || result.error || "Unable to delete study plan.");
                        deleteButton.disabled = false;
                        deleteButton.textContent = "Delete Plan";
                    }

                } catch (error) {
                    console.error("Error deleting study plan:", error);
                    alert("Something went wrong. Please try again.");

                    deleteButton.disabled = false;
                    deleteButton.textContent = "Delete Plan";
                }
            });




            container.appendChild(card);

        });

    } catch (error) {

        console.error("Error loading study plans:", error);

        container.innerHTML = "<p>Something went wrong while loading plans.</p>";

    }

}


// Prevent database content from being interpreted as HTML
function escapeHTML(value) {

    return String(value).replace(/[&<>"']/g, function (character) {

        return {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        }[character];

    });

}
