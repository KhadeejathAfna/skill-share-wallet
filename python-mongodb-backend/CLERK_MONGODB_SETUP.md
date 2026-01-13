# Clerk + MongoDB Integration Setup

This guide explains how to set up Clerk authentication with automatic MongoDB user syncing.

## How It Works

1. **User signs up via Clerk** → Clerk handles email verification
2. **Clerk sends webhook** → Flask receives user data and saves to MongoDB
3. **User logs in via Clerk** → Frontend syncs user to MongoDB (backup method)

## Setup Instructions

### 1. Configure Clerk Webhook

1. Go to your [Clerk Dashboard](https://dashboard.clerk.com)
2. Navigate to **Webhooks** in the sidebar
3. Click **Add Endpoint**
4. Enter your webhook URL:
   - **Local development**: Use a tool like [ngrok](https://ngrok.com) to expose your local server:
     ```
     ngrok http 5000
     ```
     Then use: `https://your-ngrok-url.ngrok.io/webhook/clerk`
   - **Production**: `https://your-domain.com/webhook/clerk`
5. Select events to listen for:
   - ✅ `user.created`
   - ✅ `user.updated`
6. Copy the **Signing Secret** (you'll need this for verification)

### 2. (Optional) Add Webhook Secret Verification

For production, you should verify webhook signatures. Add this to `app.py`:

```python
import hmac
import hashlib

CLERK_WEBHOOK_SECRET = os.getenv("CLERK_WEBHOOK_SECRET", "")

def verify_clerk_webhook(request):
    svix_id = request.headers.get("svix-id")
    svix_timestamp = request.headers.get("svix-timestamp")
    svix_signature = request.headers.get("svix-signature")
    
    if not all([svix_id, svix_timestamp, svix_signature]):
        return False
    
    # Verify signature (simplified - use svix library for production)
    # For now, we'll skip verification in development
    return True

# Then add to webhook endpoint:
@app.route("/webhook/clerk", methods=["POST"])
def clerk_webhook():
    if not verify_clerk_webhook(request):
        return jsonify({"error": "Invalid signature"}), 401
    # ... rest of webhook code
```

### 3. Test the Integration

1. **Start your Flask server**:
   ```bash
   cd python-mongodb-backend
   python app.py
   ```

2. **Sign up a new user**:
   - Go to `index.html` in your browser
   - Fill in the signup form
   - Verify email via Clerk
   - User should be automatically saved to MongoDB

3. **Check MongoDB Compass**:
   - Connect to `mongodb://localhost:27017`
   - Open database `app_db`
   - Check `users` collection
   - You should see the user with a `clerk_id` field

4. **Test login**:
   - Go to `login.html`
   - Login with your credentials
   - User will be synced to MongoDB if not already there

## How Users Are Stored

Users in MongoDB have this structure:
```json
{
  "_id": ObjectId("..."),
  "clerk_id": "user_2abc123...",
  "email": "user@example.com",
  "firstname": "John",
  "lastname": "Doe"
}
```

**Note**: Clerk users don't have passwords stored in MongoDB (Clerk handles authentication).

## Troubleshooting

### Users not appearing in MongoDB?

1. **Check webhook is configured**: Go to Clerk Dashboard → Webhooks → Check if events are being sent
2. **Check Flask logs**: Look for webhook errors in your terminal
3. **Manual sync**: Users are also synced on login via the `/sync-clerk-user` endpoint
4. **Check MongoDB connection**: Use `/health/db` endpoint to verify

### Webhook not receiving events?

- Make sure your webhook URL is publicly accessible (use ngrok for local dev)
- Check Clerk Dashboard → Webhooks → Recent deliveries for errors
- Verify the endpoint returns 200 status code

## API Endpoints

- `POST /webhook/clerk` - Clerk webhook (automatic user sync)
- `POST /sync-clerk-user` - Manual sync endpoint (called from frontend)
- `GET /health/db` - Check MongoDB connection
