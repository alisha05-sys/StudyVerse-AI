const registerForm = document.getElementById("register-form");
const nameInput = document.getElementById("name");
const emailInput = document.getElementById("email");
const passwordInput = document.getElementById("password");

const registerButton = document.getElementById("register-btn");
const registerMessage = document.getElementById("register-message");

registerForm.addEventListener("submit", async function (event){
    event.preventDefault();

    const name = nameInput.value.trim();
    const email = emailInput.value.trim();
    const password = passwordInput.value;

    registerMessage.textContent="";
    registerButton.disabled= true;
    registerButton.querySelector("span:first-child").textContent="Creating account...";

    try{
        const response = await fetch("/register",{
            method: "POST",
            headers:{
                "Content-Type": "application/json"
            },
            credentials: "same-origin",
            body: JSON.stringify({
                name: name,
                email: email,
                password:password
            })
        });

        const data = await response.json();

        if (!response.ok){
            registerMessage.textContent= data.message|| "Registration failed. Please try again.";

            registerMessage.style.color="#a34f4f";

            return;
        }

        registerMessage.textContent="Account created successfully! Redirecting to login...";

        registerMessage.style.color="#456b55";

        setTimeout(function(){
            window.location.href="/login";

        },  1500);
    } catch(error){
        registerMessage.textContent="Unable to connect.Please check whether the server is running."

        registerMessage.style.color="#a34f4f";
        console.error("Registration error: ", error);
    } finally{
        registerButton.disabled= false;

        registerButton.querySelector("span:first-child").textContent="Create your account";
    }

});