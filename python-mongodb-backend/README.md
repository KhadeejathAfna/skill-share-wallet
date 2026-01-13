# Python MongoDB Backend

This project is a backend application built with Python and Flask, utilizing a local MongoDB database for user profiling, transactions, credit history, and uploaded data management.

## Project Structure

```
python-mongodb-backend
├── src
│   ├── main.py                # Entry point of the application
│   ├── config.py              # Configuration settings
│   ├── models                  # Data models
│   │   ├── user.py            # User model
│   │   ├── transaction.py      # Transaction model
│   │   ├── credit_history.py   # Credit history model
│   │   └── uploaded_data.py    # Uploaded data model
│   ├── database                # Database connection and queries
│   │   ├── connection.py       # MongoDB connection handling
│   │   └── queries.py          # Database query functions
│   ├── routes                  # API routes
│   │   ├── users.py           # User-related routes
│   │   ├── transactions.py     # Transaction-related routes
│   │   ├── credit.py           # Credit history routes
│   │   └── data.py             # Uploaded data routes
│   └── utils                   # Utility functions
│       └── validators.py       # Input validation functions
├── tests                       # Unit tests
│   ├── test_models.py          # Tests for model classes
│   └── test_routes.py          # Tests for route handlers
├── requirements.txt            # Project dependencies
├── .env.example                # Example environment variables
└── README.md                   # Project documentation
```

## Setup Instructions

1. **Clone the repository:**
   ```
   git clone <repository-url>
   cd python-mongodb-backend
   ```

2. **Create a virtual environment:**
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. **Install dependencies:**
   ```
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   Copy `.env.example` to `.env` and fill in the necessary values, especially for the MongoDB connection string.

5. **Run the application:**
   ```
   python src/main.py
   ```

## Usage

The application exposes several API endpoints for managing users, transactions, credit history, and uploaded data. You can use tools like Postman or curl to interact with the API.

## API Endpoints

- **User Routes:**
  - `POST /users` - Create a new user
  - `GET /users/<user_id>` - Retrieve user profile
  - `PUT /users/<user_id>` - Update user profile
  - `DELETE /users/<user_id>` - Delete user profile

- **Transaction Routes:**
  - `POST /transactions` - Create a new transaction
  - `GET /transactions/<transaction_id>` - Retrieve transaction details

- **Credit History Routes:**
  - `GET /credit/<user_id>` - Retrieve credit history
  - `PUT /credit/<user_id>` - Update credit score

- **Data Routes:**
  - `POST /data` - Upload data
  - `GET /data/<user_id>` - Retrieve uploaded data

## Testing

To run the tests, use the following command:
```
pytest tests/
```

## License

This project is licensed under the MIT License.