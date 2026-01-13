window.addEventListener("load", async () => {
  await Clerk.load();

  const form = document.getElementById("loginForm");
  const error = document.getElementById("error");

  // Check if user is already logged in
  if (Clerk.user) {
    console.log("User already logged in:", Clerk.user);
    window.location.href = "dashboard.html";
    return;
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    error.textContent = "";

    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;

    try {
      console.log("Attempting login for email:", email);
      console.log("Password length:", password.length);
      
      // Create a sign-in session - Clerk will handle user lookup
      const signIn = await Clerk.client.signIn.create({
        identifier: email,
        password: password
      });

      console.log("✅ SignIn created:", {
        id: signIn.id,
        status: signIn.status,
        createdSessionId: signIn.createdSessionId,
        userId: signIn.userId
      });

      // Check the status
      if (signIn.status === "complete") {
        console.log("✅ SignIn complete");
        
        // Set the session as active
        if (signIn.createdSessionId) {
          console.log("Setting active session:", signIn.createdSessionId);
          
          await Clerk.setActive({
            session: signIn.createdSessionId
          });

          console.log("✅ Session set. Logging in user...");
          console.log("Current user:", Clerk.user);

          // Redirect to dashboard
          setTimeout(() => {
            window.location.href = "dashboard.html";
          }, 500);
        } else {
          error.textContent = "Login successful but session not created.";
          console.error("No session created");
        }
      } else {
        console.log("SignIn status:", signIn.status);
        
        // Handle additional verification if needed
        if (signIn.status === "needs_second_factor") {
          console.log("Second factor required");
          console.log("Available factors:", signIn.supportedSecondFactors);
          
          // This usually means the user account is not properly set up
          // Only show 2FA if there are actually factors available
          if (signIn.supportedSecondFactors && signIn.supportedSecondFactors.length > 0) {
            error.textContent = "⚠️ Second factor authentication is required.";
          } else {
            // No actual factors but 2FA status is set - likely a configuration issue
            console.error("2FA required but no factors available - account may be misconfigured");
            error.textContent = "Account configuration issue. Please contact support or try signing up with a new email.";
          }
        } 
        else if (signIn.status === "needs_identifier") {
          error.textContent = "Please provide your email.";
        } 
        else if (signIn.status === "needs_password") {
          error.textContent = "Please provide a password.";
        }
        else {
          console.log("Full signIn object:", signIn);
          error.textContent = "Login incomplete. Status: " + signIn.status;
        }
      }

    } catch (err) {
      console.error("Login error:", err);
      console.error("Full error object:", err);
      console.error("Error details:", err.errors);

      if (err.errors && err.errors.length > 0) {
        const errorMsg = err.errors[0].message;
        const errorCode = err.errors[0].code;
        
        console.error("Clerk error:", errorMsg);
        console.error("Error code:", errorCode);

        // Handle specific error messages
        if (errorMsg.toLowerCase().includes("invalid password") || errorMsg.toLowerCase().includes("password")) {
          error.textContent = "Invalid email or password.";
        } 
        else if (errorMsg.toLowerCase().includes("couldn't find") || errorMsg.toLowerCase().includes("not found") || errorMsg.toLowerCase().includes("no account")) {
          // User not found - they might need to sign up
          error.textContent = "No account found with this email. Please sign up first and verify your email.";
          
          // Add a link to signup
          const signupLink = document.createElement('a');
          signupLink.href = 'index.html';
          signupLink.textContent = ' Sign up here';
          signupLink.style.color = '#007bff';
          signupLink.style.textDecoration = 'underline';
          signupLink.style.cursor = 'pointer';
          signupLink.style.marginLeft = '5px';
          
          error.appendChild(signupLink);
        } 
        else if (errorMsg.toLowerCase().includes("identifier")) {
          error.textContent = "Please enter a valid email address.";
        }
        else {
          error.textContent = errorMsg;
        }
      } else {
        error.textContent = "Login failed: " + (err.message || "Unknown error");
      }
    }
  });
});
