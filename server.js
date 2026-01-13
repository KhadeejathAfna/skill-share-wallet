const express = require('express');
const cors = require('cors');
const { Webhook } = require('svix');

const app = express();
app.use(cors());
app.use(express.json());

// This should be your Clerk Secret Key from environment
const CLERK_SECRET_KEY = process.env.CLERK_SECRET_KEY || 'sk_test_YOUR_SECRET_KEY_HERE';

// Simple in-memory database (for demo - use real DB in production)
const users = new Map();

// ===== WEBHOOK ENDPOINT =====
// Clerk sends events here when users are created/updated
app.post('/webhook/clerk', async (req, res) => {
  console.log('Webhook received:', req.body);

  try {
    const { type, data } = req.body;

    // Handle user creation events
    if (type === 'user.created') {
      const userData = {
        id: data.id,
        email: data.email_addresses[0]?.email_address,
        firstName: data.first_name,
        lastName: data.last_name,
        createdAt: new Date(data.created_at)
      };

      users.set(data.id, userData);
      console.log('✅ User created in system:', userData);
    }

    // Handle user update events
    if (type === 'user.updated') {
      const userData = {
        id: data.id,
        email: data.email_addresses[0]?.email_address,
        firstName: data.first_name,
        lastName: data.last_name,
        createdAt: new Date(data.created_at)
      };

      users.set(data.id, userData);
      console.log('✅ User updated:', userData);
    }

    res.status(200).json({ success: true });
  } catch (err) {
    console.error('Webhook error:', err);
    res.status(500).json({ error: err.message });
  }
});

// ===== API ENDPOINTS =====

// Check if user exists (for login validation)
app.get('/api/user/:email', (req, res) => {
  const email = req.params.email.toLowerCase();
  
  for (const [, user] of users) {
    if (user.email.toLowerCase() === email) {
      return res.json({ exists: true, user });
    }
  }
  
  res.json({ exists: false });
});

// Get all users (debug endpoint)
app.get('/api/users', (req, res) => {
  const userList = Array.from(users.values());
  res.json({ count: userList.length, users: userList });
});

// Health check
app.get('/health', (req, res) => {
  res.json({ status: 'ok', usersCount: users.size });
});

const PORT = process.env.PORT || 3001;
app.listen(PORT, () => {
  console.log(`\n🚀 Server running on http://localhost:${PORT}`);
  console.log(`📝 Webhook endpoint: http://localhost:${PORT}/webhook/clerk`);
  console.log(`👥 Users endpoint: http://localhost:${PORT}/api/users\n`);
});
