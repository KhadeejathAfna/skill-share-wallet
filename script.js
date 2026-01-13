window.addEventListener("load", async () => {
  await Clerk.load();

  const form = document.getElementById("signupForm");
  const error = document.getElementById("error");

  // Check if user is already logged in
  if (Clerk.user) {
    console.log("User already logged in");
    window.location.href = "dashboard.html";
    return;
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    error.textContent = "";

    const firstName = document.getElementById("firstName").value;
    const lastName = document.getElementById("lastName").value;
    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;

    try {
      console.log("Starting signup process...");
      console.log("Email:", email);
      
      // Delete any existing signup to start fresh
      if (Clerk.client.signUp) {
        console.log("Clearing existing signup session");
      }
      
      // Create the signup
      const signUp = await Clerk.client.signUp.create({
        firstName: firstName || "User",
        lastName: lastName || "",
        emailAddress: email,
        password: password
      });

      console.log("✅ SignUp created:", {
        id: signUp.id,
        status: signUp.status,
        userId: signUp.userId,
        verifications: signUp.verifications
      });

      // Verify that the signup object is properly initialized
      if (!signUp.id) {
        throw new Error("SignUp was not properly created");
      }

      // Prepare email verification
      console.log("Preparing email verification...");
      
      const prepareResult = await signUp.prepareEmailAddressVerification({ 
        strategy: "email_code" 
      });

      console.log("✅ Email verification prepared:", prepareResult);
      
      error.textContent = "✅ Check your email for verification code";
      
      // Redirect to verify page
      setTimeout(() => {
        window.location.href = "verify.html";
      }, 1000);

    } catch (err) {
      console.error("❌ Signup error:", err);
      console.error("Error message:", err.message);
      console.error("Error details:", err.errors);
      console.error("Full error:", err);
      
      if (err.errors && err.errors.length > 0) {
        error.textContent = "Error: " + err.errors[0].message;
      } else {
        error.textContent = "Signup failed: " + (err.message || "Unknown error");
      }
    }
  });
});
