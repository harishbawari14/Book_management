"""
User model for authentication system
"""
import psycopg2
from psycopg2.extras import RealDictCursor
from werkzeug.security import generate_password_hash, check_password_hash
from typing import Optional, Dict, Any
from datetime import datetime

class User:
    """User model for handling authentication and user data"""
    
    def __init__(self, username: str, email: str, password: str = None, 
                 user_id: int = None, password_hash: str = None, 
                 created_at: datetime = None, updated_at: datetime = None):
        """
        Initialize User object
        
        Args:
            username: Unique username
            email: Unique email address
            password: Plain text password (will be hashed)
            user_id: Database ID (for existing users)
            password_hash: Pre-hashed password (for loading from DB)
            created_at: Creation timestamp
            updated_at: Last update timestamp
        """
        self.id = user_id
        self.username = username
        self.email = email
        self.created_at = created_at
        self.updated_at = updated_at
        
        if password:
            self.password_hash = generate_password_hash(password)
        elif password_hash:
            self.password_hash = password_hash
        else:
            raise ValueError("Either password or password_hash must be provided")
    
    def check_password(self, password: str) -> bool:
        """
        Verify password against stored hash
        
        Args:
            password: Plain text password to verify
            
        Returns:
            bool: True if password matches, False otherwise
        """
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert user object to dictionary (excluding password hash)
        
        Returns:
            dict: User data without sensitive information
        """
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    @staticmethod
    def get_db_connection():
        """Get database connection using same config as main app"""
        db_config = {
            'host': 'localhost',
            'user': 'postgres',
            'password': 'password123',
            'dbname': 'flask_demo'
        }
        return psycopg2.connect(**db_config)
    
    @staticmethod
    def find_by_username(username: str) -> Optional['User']:
        """
        Find user by username
        
        Args:
            username: Username to search for
            
        Returns:
            User object if found, None otherwise
        """
        try:
            connection = User.get_db_connection()
            cursor = connection.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute(
                "SELECT * FROM users WHERE username = %s",
                (username,)
            )
            
            user_data = cursor.fetchone()
            
            if user_data:
                return User(
                    user_id=user_data['id'],
                    username=user_data['username'],
                    email=user_data['email'],
                    password_hash=user_data['password_hash'],
                    created_at=user_data['created_at'],
                    updated_at=user_data['updated_at']
                )
            
            return None
            
        except Exception as e:
            print(f"Error finding user by username: {e}")
            return None
        finally:
            if 'cursor' in locals():
                cursor.close()
            if 'connection' in locals():
                connection.close()
    
    @staticmethod
    def find_by_email(email: str) -> Optional['User']:
        """
        Find user by email
        
        Args:
            email: Email to search for
            
        Returns:
            User object if found, None otherwise
        """
        try:
            connection = User.get_db_connection()
            cursor = connection.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute(
                "SELECT * FROM users WHERE email = %s",
                (email,)
            )
            
            user_data = cursor.fetchone()
            
            if user_data:
                return User(
                    user_id=user_data['id'],
                    username=user_data['username'],
                    email=user_data['email'],
                    password_hash=user_data['password_hash'],
                    created_at=user_data['created_at'],
                    updated_at=user_data['updated_at']
                )
            
            return None
            
        except Exception as e:
            print(f"Error finding user by email: {e}")
            return None
        finally:
            if 'cursor' in locals():
                cursor.close()
            if 'connection' in locals():
                connection.close()
    
    @staticmethod
    def find_by_id(user_id: int) -> Optional['User']:
        """
        Find user by ID
        
        Args:
            user_id: User ID to search for
            
        Returns:
            User object if found, None otherwise
        """
        try:
            connection = User.get_db_connection()
            cursor = connection.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute(
                "SELECT * FROM users WHERE id = %s",
                (user_id,)
            )
            
            user_data = cursor.fetchone()
            
            if user_data:
                return User(
                    user_id=user_data['id'],
                    username=user_data['username'],
                    email=user_data['email'],
                    password_hash=user_data['password_hash'],
                    created_at=user_data['created_at'],
                    updated_at=user_data['updated_at']
                )
            
            return None
            
        except Exception as e:
            print(f"Error finding user by ID: {e}")
            return None
        finally:
            if 'cursor' in locals():
                cursor.close()
            if 'connection' in locals():
                connection.close()
    
    def save(self) -> bool:
        """
        Save user to database (create new user)
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            connection = User.get_db_connection()
            cursor = connection.cursor()
            
            cursor.execute(
                """
                INSERT INTO users (username, email, password_hash, created_at, updated_at)
                VALUES (%s, %s, %s, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                RETURNING id, created_at, updated_at
                """,
                (self.username, self.email, self.password_hash)
            )
            
            result = cursor.fetchone()
            self.id = result[0]
            self.created_at = result[1]
            self.updated_at = result[2]
            
            connection.commit()
            return True
            
        except psycopg2.IntegrityError as e:
            print(f"User creation failed - duplicate data: {e}")
            return False
        except Exception as e:
            print(f"Error saving user: {e}")
            return False
        finally:
            if 'cursor' in locals():
                cursor.close()
            if 'connection' in locals():
                connection.close()
    
    @staticmethod
    def validate_registration_data(data: Dict[str, Any]) -> Dict[str, str]:
        """
        Validate user registration data
        
        Args:
            data: Dictionary containing registration data
            
        Returns:
            dict: Dictionary of validation errors (empty if valid)
        """
        errors = {}
        
        # Check required fields
        if not data.get('username'):
            errors['username'] = 'Username is required'
        elif len(data['username']) < 3:
            errors['username'] = 'Username must be at least 3 characters long'
        elif len(data['username']) > 80:
            errors['username'] = 'Username must be less than 80 characters'
        
        if not data.get('email'):
            errors['email'] = 'Email is required'
        elif '@' not in data['email'] or '.' not in data['email']:
            errors['email'] = 'Invalid email format'
        elif len(data['email']) > 120:
            errors['email'] = 'Email must be less than 120 characters'
        
        if not data.get('password'):
            errors['password'] = 'Password is required'
        elif len(data['password']) < 6:
            errors['password'] = 'Password must be at least 6 characters long'
        
        # Check for existing users
        if not errors.get('username') and User.find_by_username(data['username']):
            errors['username'] = 'Username already exists'
        
        if not errors.get('email') and User.find_by_email(data['email']):
            errors['email'] = 'Email already exists'
        
        return errors