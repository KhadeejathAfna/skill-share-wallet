window.addEventListener("load", async () => {
  await Clerk.load();

  const form = document.getElementById("verifyForm");
  const error = document.getElementById("error");

  // Retrieve signup
  const signUp = Clerk.client.signUp;

  if (!signUp) {
    error.textContent = "Signup expired. Please sign up again.";
    return;
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    error.textContent = "";

    const code = document.getElementById("code").value;

    try {
      // 3️⃣ VERIFY EMAIL CODE
      const result = await signUp.attemptEmailAddressVerification({
        code,
      });

      console.log("Verification result:", result);

      // 4️⃣ USER IS CREATED ONLY HERE
      if (result.status === "complete") {
        // 5️⃣ ACTIVATE SESSION (LOG IN)
        await Clerk.setActive({
          session: result.createdSessionId,
        });

        window.location.href = "dashboard.html";
        return;
      }

      // If still missing data → developer mistake
      console.error("Missing fields:", result.missingFields);
      error.textContent =
        "Signup incomplete. Missing: " +
        result.missingFields?.join(", ");

    } catch (err) {
      console.error(err);
      error.textContent =
        err.errors?.[0]?.message || "Invalid verification code.";
    }
  });
});
