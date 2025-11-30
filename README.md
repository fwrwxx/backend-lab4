# Лабораторна 4 - JWT Аутентифікація

## Завдання
- Додати JWT аутентифікацію до Flask додатку
- Реалізувати ендпоінти реєстрації та логіну
- Захистити ендпоінти декоратором `@jwt_required()`

## Технології
- Flask
- Flask-JWT-Extended
- PostgreSQL
- SQLAlchemy
- Marshmallow

## Ендпоінти

### Аутентифікація
```http
POST /api/register
{
  "username": "user123",
  "password": "pass123"
}

POST /api/login
{
  "username": "user123",
  "password": "pass123"
}
```

### Захищені ендпоінти
```http
GET /api/users
GET /api/accounts
POST /api/accounts
GET /api/records
POST /api/records
```

### Встановлення
```http
# Встановити залежності
pip install flask flask-jwt-extended flask-sqlalchemy flask-marshmallow passlib psycopg2-binary

# Оновити requirements.txt
pip freeze > requirements.txt

# Запустити додаток
python app.py
```

### Конфігурація
```http
# config.py
JWT_SECRET_KEY = "your-secret-key-here"
SQLALCHEMY_DATABASE_URI = "postgresql://user:pass@localhost/db"
```

