document.addEventListener("DOMContentLoaded", () => {
    const loginForm = document.getElementById("loginForm");
    const usernameInput = document.getElementById("username");
    const passwordInput = document.getElementById("password");
    
    const forgotPasswordLink = document.getElementById("forgotPasswordLink");
    const loginSection = document.getElementById("loginSection");
    const securitySection = document.getElementById("securitySection");
    const backToLoginBtn = document.getElementById("backToLoginBtn");
    const securityForm = document.getElementById("securityForm");
    const securityQuestionText = document.getElementById("securityQuestionText");
    const securityAnswerInput = document.getElementById("securityAnswer");

    loginForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        
        const formData = new FormData();
        formData.append('username', usernameInput.value.trim());
        formData.append('password', passwordInput.value.trim());

        try {
            const response = await fetch('http://127.0.0.1:8000/login', {
                method: 'POST',
                body: formData
            });
            const data = await response.json();
            if (!response.ok) {
                alert(`Login failed: ${data.detail || 'Incorrect username or password'}`);
                return;
            }
            if (data.access_token) {
                localStorage.setItem('access_token', data.access_token);
                alert("Login successful!");
                window.location.href = "./MainHomePage.html"; 
            }
        } catch (error) {
            console.error("Login error:", error);
            alert("Could not connect to the server.");
        }
    });

    forgotPasswordLink.addEventListener("click", async (e) => {
        e.preventDefault();
        const username = usernameInput.value.trim();
        if (!username) {
            alert("Please enter your username first to recover your password.");
            return;
        }

        try {
            const response = await fetch(`http://127.0.0.1:8000/get-security-question/${username}`);
            if (!response.ok) {
                const errorData = await response.json();
                alert(`Error: ${errorData.detail}`);
                return;
            }

            const data = await response.json();
            securityQuestionText.textContent = data.securityQuestion;
            loginSection.style.display = "none";
            securitySection.style.display = "block";

        } catch (error) {
            console.error("Error fetching security question:", error);
            alert("Could not connect to the server.");
        }
    });

    backToLoginBtn.addEventListener("click", () => {
        loginSection.style.display = "block";
        securitySection.style.display = "none";
    });

    securityForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        // In a real app, this would verify the answer and then redirect to a password reset form.
        // For now, we will just show an alert.
        alert("Verification successful! In a real app, you would now be prompted to set a new password.");
        loginSection.style.display = "block";
        securitySection.style.display = "none";
    });
});
