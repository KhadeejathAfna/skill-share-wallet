def validate_email(email):
    import re
    email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    return re.match(email_regex, email) is not None

def validate_username(username):
    return len(username) >= 3 and len(username) <= 30

def validate_password(password):
    return len(password) >= 8

def validate_transaction_amount(amount):
    return isinstance(amount, (int, float)) and amount > 0

def validate_credit_score(score):
    return isinstance(score, int) and 300 <= score <= 850

def validate_uploaded_file(file_name):
    allowed_extensions = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif'}
    return '.' in file_name and file_name.rsplit('.', 1)[1].lower() in allowed_extensions