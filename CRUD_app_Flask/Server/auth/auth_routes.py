"""
Authentication routes blueprint for user registration and login
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from models.user import User
from datetime import timedelta
import re

# Create authentication blueprint
auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/register', methods=['POST'])
def register():
    """
    User registration endpoint
    ---
    tags:
      - Authentication
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - username
            - email
            - password
          properties:
            username:
              type: string
              minLength: 3
              maxLength: 80
              example: "john_doe"
            email:
              type: string
              format: email
              maxLength: 120
              example: "john@example.com"
            password:
              type: string
              minLength: 6
              example: "SecurePass123"
    responses:
      201:
        description: User registered successfully
        schema:
          type: object
          properties:
            message:
              type: string
            user:
              type: object
              properties:
                id:
                  type: integer
                username:
                  type: string
                email:
                  type: string
      400:
        description: Validation errors or duplicate data
        schema:
          type: object
          properties:
            error:
              type: string
            details:
              type: object
      500:
        description: Internal server error
    """
    try:
        # Validate request content type
        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400
        
        data = request.get_json()
        
        # Validate registration data
        validation_errors = User.validate_registration_data(data)
        if validation_errors:
            return jsonify({
                "error": "Validation failed",
                "details": validation_errors
            }), 400
        
        # Create new user
        user = User(
            username=data['username'],
            email=data['email'],
            password=data['password']
        )
        
        # Save user to database
        if user.save():
            return jsonify({
                "message": "User registered successfully",
                "user": user.to_dict()
            }), 201
        else:
            return jsonify({
                "error": "Registration failed",
                "details": "Could not create user account"
            }), 500
            
    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "details": str(e)
        }), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """
    User login endpoint
    ---
    tags:
      - Authentication
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - username
            - password
          properties:
            username:
              type: string
              example: "john_doe"
            password:
              type: string
              example: "SecurePass123"
    responses:
      200:
        description: Login successful
        schema:
          type: object
          properties:
            access_token:
              type: string
            user:
              type: object
              properties:
                id:
                  type: integer
                username:
                  type: string
                email:
                  type: string
      401:
        description: Invalid credentials
        schema:
          type: object
          properties:
            error:
              type: string
            code:
              type: string
      400:
        description: Missing required fields
      500:
        description: Internal server error
    """
    try:
        # Validate request content type
        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400
        
        data = request.get_json()
        
        # Validate required fields
        if not data.get('username'):
            return jsonify({"error": "Username is required"}), 400
        if not data.get('password'):
            return jsonify({"error": "Password is required"}), 400
        
        # Find user by username
        user = User.find_by_username(data['username'])
        
        if not user:
            return jsonify({
                "error": "Invalid credentials",
                "code": "AUTH_INVALID_CREDENTIALS"
            }), 401
        
        # Verify password
        if not user.check_password(data['password']):
            return jsonify({
                "error": "Invalid credentials", 
                "code": "AUTH_INVALID_CREDENTIALS"
            }), 401
        
        # Create JWT token
        access_token = create_access_token(
            identity=user.id,
            additional_claims={
                'username': user.username,
                'email': user.email
            },
            expires_delta=timedelta(hours=24)
        )
        
        return jsonify({
            "access_token": access_token,
            "user": user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "details": str(e)
        }), 500

@auth_bp.route('/protected', methods=['GET'])
@jwt_required()
def protected():
    """
    Test protected route to verify JWT authentication
    ---
    tags:
      - Authentication
    security:
      - Bearer: []
    responses:
      200:
        description: Access granted
        schema:
          type: object
          properties:
            message:
              type: string
            user_id:
              type: integer
            user_info:
              type: object
      401:
        description: Unauthorized - invalid or missing token
        schema:
          type: object
          properties:
            error:
              type: string
            code:
              type: string
    """
    try:
        # Get current user ID from JWT token
        current_user_id = get_jwt_identity()
        
        # Get user information
        user = User.find_by_id(current_user_id)
        
        if not user:
            return jsonify({
                "error": "User not found",
                "code": "USER_NOT_FOUND"
            }), 404
        
        return jsonify({
            "message": "Access granted to protected route",
            "user_id": current_user_id,
            "user_info": user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "details": str(e)
        }), 500

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """
    Get current user information
    ---
    tags:
      - Authentication
    security:
      - Bearer: []
    responses:
      200:
        description: Current user information
        schema:
          type: object
          properties:
            user:
              type: object
              properties:
                id:
                  type: integer
                username:
                  type: string
                email:
                  type: string
      401:
        description: Unauthorized
      404:
        description: User not found
    """
    try:
        current_user_id = get_jwt_identity()
        user = User.find_by_id(current_user_id)
        
        if not user:
            return jsonify({
                "error": "User not found",
                "code": "USER_NOT_FOUND"
            }), 404
        
        return jsonify({
            "user": user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "details": str(e)
        }), 500