"""
Authentication Routes for Flask API.

Provides endpoints for user registration and login.
"""

from flask import request, g
from flask_restful import Resource

from api.auth import (
    authenticate_user,
    register_user,
    generate_token,
    token_required,
)



class AuthRegister(Resource):
    """
    User Registration endpoint.
    
    POST /api/auth/register
    """
    
    def post(self):
        """
        Register a new user.
        
        Request body:
        {
            "email": "user@example.com",
            "password": "password123",
            "full_name": "John Doe",
        }
        
        Returns:
            201: User created successfully with JWT token
            400: Invalid request data
            409: Email already registered
        """
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['email', 'password', 'full_name']
        for field in required_fields:
            if not data.get(field):
                return {
                    'error': 'Validation error',
                    'message': f'Missing required field: {field}'
                }, 400
        
        # Validate email format
        email = data['email'].strip().lower()
        if '@' not in email or '.' not in email:
            return {
                'error': 'Validation error',
                'message': 'Invalid email format'
            }, 400
        
        # Validate password length
        password = data['password']
        if len(password) < 6:
            return {
                'error': 'Validation error',
                'message': 'Password must be at least 6 characters'
            }, 400
        
        # Register user
        user, error = register_user(
            email=email,
            password=password,
            full_name=data['full_name'].strip(),
        )
        
        if error:
            if 'already registered' in error:
                return {
                    'error': 'Conflict',
                    'message': error
                }, 409
            return {
                'error': 'Registration failed',
                'message': error
            }, 400
        
        # Generate JWT token
        token = generate_token(
            user_id=user.id,
            email=user.email,
            role=user.role.value,
        )
        
        return {
            'message': 'User registered successfully',
            'user': {
                'id': user.id,
                'email': user.email,
                'full_name': user.full_name,
                'role': user.role.value,
            },
            'token': token
        }, 201


class AuthLogin(Resource):
    """
    User Login endpoint.
    
    POST /api/auth/login
    """
    
    def post(self):
        """
        Authenticate user and return JWT token.
        
        Request body:
        {
            "email": "user@example.com",
            "password": "password123"
        }
        
        Returns:
            200: Login successful with JWT token
            400: Invalid request data
            401: Invalid credentials
        """
        data = request.get_json()
        
        # Validate required fields
        if not data.get('email') or not data.get('password'):
            return {
                'error': 'Validation error',
                'message': 'Email and password are required'
            }, 400
        
        email = data['email'].strip().lower()
        password = data['password']
        
        # Authenticate user
        user = authenticate_user(email, password)
        
        if not user:
            return {
                'error': 'Authentication failed',
                'message': 'Invalid email or password'
            }, 401
        
        # Generate JWT token
        token = generate_token(
            user_id=user.id,
            email=user.email,
            role=user.role.value,
        )
        
        return {
            'message': 'Login successful',
            'user': {
                'id': user.id,
                'email': user.email,
                'full_name': user.full_name,
                'role': user.role.value,
            },
            'token': token
        }, 200


class AuthMe(Resource):
    """
    Get current user info endpoint.
    
    GET /api/auth/me
    """
    @token_required
    def get(self):
        """
        Get current authenticated user's information.
        
        Requires Authorization header with Bearer token.
        
        Returns:
            200: Current user info
            401: Not authenticated
        """
        user = g.current_user

        return {
                'user': {
                    'id': user['user_id'],
                    'email': user['email'],
                    'role': user['role'],
                }
            }, 200
            
        
