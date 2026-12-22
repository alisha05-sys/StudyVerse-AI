const loginForm = document.getElementById("login-form");
const emailInput = document.getElementById("email");
const passwordInput = document.getElementById("password");

const loginButton = document.getElementById("login-btn");
const loginMessage = document.getElementById("login-message");

//Handles  login form submission

loginForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    const email= emailInput.value.trim();
    const password = passwordInput.value;

    loginMessage.textContent="";

    loginButton.disabled = true;
    loginButton.querySelector("span:first-child").textContent = "Signing you in...";

    try {

        // 3. Send login details to Flask
        const response = await fetch("/login", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            credentials: "same-origin",

            body: JSON.stringify({
                email: email,
                password: password
            })

        });


        // 4. Read Flask's JSON response
        const data = await response.json();


        // 5. Handle unsuccessful login
        if (!response.ok) {

            loginMessage.textContent =
                data.message || "Login failed. Please try again.";

            loginMessage.style.color = "#a34f4f";

            return;
        }


        // 6. Handle successful login
        loginMessage.textContent =
            "Login successful! Welcome back 🌿";

        loginMessage.style.color = "#456b55";


        // 7. Redirect after successful authentication
        setTimeout(function () {

            window.location.href = "/dashboard";

        }, 1000);


    } catch (error) {

        // Handle network or unexpected errors
        loginMessage.textContent =
            "Unable to connect. Please check that the server is running.";

        loginMessage.style.color = "#a34f4f";

        console.error("Login error:", error);


    } finally {

        // Re-enable the button after the request finishes
        loginButton.disabled = false;

        loginButton.querySelector("span:first-child").textContent =
            "Continue to your space";

    }


});