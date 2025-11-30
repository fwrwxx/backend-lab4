from flask import Blueprint, request, jsonify
from models import User, Account, Record
from extensions import db
from schemas import user_schema, users_schema, account_schema, accounts_schema, record_schema, records_schema
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from passlib.hash import pbkdf2_sha256

api_bp = Blueprint('api', __name__)

# ------------------------
# AUTH — Реєстрація
# ------------------------
@api_bp.post("/register")
def register():
    try:
        data = request.json

        # Валідація вхідних даних
        if not data or 'username' not in data or 'password' not in data:
            return {"error": "Username and password are required"}, 400

        if User.query.filter_by(username=data["username"]).first():
            return {"error": "Username already exists"}, 400

        user = User(
            username=data["username"],
            password=pbkdf2_sha256.hash(data["password"])
        )

        db.session.add(user)
        db.session.commit()

        return {"message": "User created successfully"}, 201
    except Exception as e:
        db.session.rollback()
        return {"error": "Internal server error"}, 500


# ------------------------
# AUTH — Логін
# ------------------------
@api_bp.post("/login")
def login():
    try:
        data = request.json

        # Валідація вхідних даних
        if not data or 'username' not in data or 'password' not in data:
            return {"error": "Username and password are required"}, 400

        user = User.query.filter_by(username=data["username"]).first()

        if user and pbkdf2_sha256.verify(data["password"], user.password):
            token = create_access_token(identity=user.id)
            return {"access_token": token}, 200

        return {"error": "Invalid credentials"}, 401
    except Exception as e:
        return {"error": "Internal server error"}, 500


# ------------------------
# USERS (Захищені)
# ------------------------
@api_bp.get('/users')
@jwt_required()
def get_users():
    try:
        users = User.query.all()
        return users_schema.jsonify(users)
    except Exception as e:
        return {"error": "Internal server error"}, 500

@api_bp.get('/users/<int:user_id>')
@jwt_required()
def get_user(user_id):
    try:
        user = User.query.get_or_404(user_id)
        return user_schema.jsonify(user)
    except Exception as e:
        return {"error": "User not found"}, 404

# ------------------------
# ACCOUNTS (Захищені)
# ------------------------
@api_bp.post('/accounts')
@jwt_required()
def create_account():
    try:
        data = request.json
        user_id = get_jwt_identity()

        # Валідація вхідних даних
        if not data or 'name' not in data:
            return {"error": "Account name is required"}, 400

        acc = Account(
            user_id=user_id, 
            name=data['name'], 
            balance=data.get('balance', 0)
        )
        
        db.session.add(acc)
        db.session.commit()
        return account_schema.jsonify(acc), 201
    except Exception as e:
        db.session.rollback()
        return {"error": "Internal server error"}, 500

@api_bp.get('/accounts')
@jwt_required()
def get_accounts():
    try:
        user_id = get_jwt_identity()
        accounts = Account.query.filter_by(user_id=user_id).all()
        return accounts_schema.jsonify(accounts)
    except Exception as e:
        return {"error": "Internal server error"}, 500

@api_bp.get('/accounts/<int:account_id>')
@jwt_required()
def get_account(account_id):
    try:
        user_id = get_jwt_identity()
        account = Account.query.filter_by(id=account_id, user_id=user_id).first()
        
        if not account:
            return {"error": "Account not found"}, 404
            
        return account_schema.jsonify(account)
    except Exception as e:
        return {"error": "Internal server error"}, 500

# ------------------------
# RECORDS (Захищені)
# ------------------------
@api_bp.post('/records')
@jwt_required()
def create_record():
    try:
        data = request.json
        user_id = get_jwt_identity()

        # Валідація вхідних даних
        required_fields = ['account_id', 'amount', 'type']
        if not data or not all(field in data for field in required_fields):
            return {"error": "account_id, amount and type are required"}, 400

        acc = Account.query.get(data['account_id'])

        if not acc or acc.user_id != user_id:
            return {"error": "Account not found"}, 404

        amount = float(data['amount'])
        rec_type = data['type']

        if rec_type == "income":
            acc.balance += amount
        elif rec_type == "expense":
            if acc.balance < amount:
                return {"error": "Insufficient funds"}, 400
            acc.balance -= amount
        else:
            return {"error": "Type must be 'income' or 'expense'"}, 400

        rec = Record(account_id=acc.id, amount=amount, type=rec_type)

        db.session.add(rec)
        db.session.commit()

        return record_schema.jsonify(rec), 201
    except ValueError:
        return {"error": "Amount must be a valid number"}, 400
    except Exception as e:
        db.session.rollback()
        return {"error": "Internal server error"}, 500

@api_bp.get('/records')
@jwt_required()
def get_records():
    try:
        user_id = get_jwt_identity()
        user_accounts = Account.query.filter_by(user_id=user_id).all()
        account_ids = [account.id for account in user_accounts]
        
        records = Record.query.filter(Record.account_id.in_(account_ids)).all()
        return records_schema.jsonify(records)
    except Exception as e:
        return {"error": "Internal server error"}, 500

@api_bp.get('/records/<int:record_id>')
@jwt_required()
def get_record(record_id):
    try:
        user_id = get_jwt_identity()
        record = Record.query.join(Account).filter(
            Record.id == record_id, 
            Account.user_id == user_id
        ).first()
        
        if not record:
            return {"error": "Record not found"}, 404
            
        return record_schema.jsonify(record)
    except Exception as e:
        return {"error": "Internal server error"}, 500