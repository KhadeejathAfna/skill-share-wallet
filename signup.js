window.addEventListener('load', () => {
  const form = document.getElementById('signupForm');
  const error = document.getElementById('error');

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    error.textContent = '';

    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;

    try {
      const res = await fetch('/api/auth/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password })
      });
      const body = await res.json();
      if (!res.ok) throw new Error(body.error || 'Signup failed');
      // store token
      localStorage.setItem('token', body.token);
      // redirect
      window.location.href = 'dashboard.html';
    } catch (err) {
      console.error(err);
      error.textContent = err.message || 'Signup failed';
    }
  });
});
