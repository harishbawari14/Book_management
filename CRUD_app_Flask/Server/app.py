from flask import Flask, jsonify, request
from flask_cors import CORS
from flasgger import Swagger
import psycopg2
from psycopg2 import OperationalError, IntegrityError, DataError, DatabaseError
from psycopg2.extras import RealDictCursor
from datetime import datetime
import os

# Try to import JWT and dotenv, handle gracefully if not available
try:
    from flask_jwt_extended import JWTManager, jwt_required
    from dotenv import load_dotenv
    JWT_AVAILABLE = True
    load_dotenv()
except ImportError:
    JWT_AVAILABLE = False
    print("Warning: JWT dependencies not available. Authentication features disabled.")
    # Create a dummy decorator for when JWT is not available
    def jwt_required():
        def decorator(f):
            return f
        return decorator

app = Flask(__name__)
CORS(app)

# JWT Configuration (only if available)
if JWT_AVAILABLE:
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'your-super-secret-jwt-key-change-this-in-production')
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES', 86400))  # 24 hours
    jwt = JWTManager(app)

# --- Swagger Configuration ---
swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "Book CRUD API",
        "description": "Flask REST API for managing books with PostgreSQL backend",
        "version": "1.0.0",
        "contact": {
            "name": "IBS Developer",
            "email": "developer@example.com",
        },
    },
    "basePath": "/",
}
swagger = Swagger(app, template=swagger_template)

# Register authentication blueprint (only if JWT is available)
if JWT_AVAILABLE:
    try:
        from auth import auth_bp
        app.register_blueprint(auth_bp)
        print("✓ Authentication routes registered")
    except ImportError as e:
        print(f"Warning: Could not register auth routes: {e}")

# --- Database configuration ---
# db_config = {
#     'host': 'localhost',
#     'user': 'postgres',
#     'password': '123456',
#     'dbname': 'CRUD_flask'
# }
db_config = {
    'host': 'localhost',
    'user': 'postgres',
    'password': 'password123',
    'dbname': 'flask_demo'
}

# --- Utility: Database connection ---
def get_db_connection():
    try:
        connection = psycopg2.connect(**db_config)
        return connection
    except OperationalError as e:
        raise OperationalError(f"Database connection failed: {str(e)}")

# --- Global Error Handlers ---
@app.errorhandler(400)
def bad_request_error(e):
    return jsonify({"error": "Bad Request", "details": str(e)}), 400

@app.errorhandler(404)
def not_found_error(e):
    return jsonify({"error": "Resource not found"}), 404

@app.errorhandler(500)
def internal_error(e):
    return jsonify({"error": "Internal Server Error", "details": str(e)}), 500

@app.errorhandler(Exception)
def generic_error(e):
    return jsonify({"error": "Unexpected Error", "details": str(e)}), 500

# --- JWT Error Handlers (only if JWT is available) ---
if JWT_AVAILABLE:
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({
            "error": "Token expired",
            "code": "TOKEN_EXPIRED"
        }), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({
            "error": "Invalid token",
            "code": "TOKEN_INVALID"
        }), 401

    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify({
            "error": "Authorization token required",
            "code": "TOKEN_MISSING"
        }), 401

# --- Validation Helper ---
def validate_book_data(data):
    if not data:
        return "Missing request body"
    required_fields = ['publisher', 'name', 'date', 'cost']
    for field in required_fields:
        if field not in data:
            return f"Missing field: {field}"
    try:
        datetime.strptime(data['date'], "%Y-%m-%d")
    except ValueError:
        return "Invalid date format. Use YYYY-MM-DD."
    try:
        float(data['cost'])
    except (ValueError, TypeError):
        return "Invalid cost. Must be a numeric value."
    return None

# --- Routes ---
@app.route('/', methods=['GET'])
def get_books():
    """
    Get all books
    ---
    tags:
      - Books
    responses:
      200:
        description: List of all books
        schema:
          type: array
          items:
            type: object
            properties:
              id:
                type: integer
              publisher:
                type: string
              name:
                type: string
              date:
                type: string
                format: date
              cost:
                type: number
      503:
        description: Database unavailable
      500:
        description: Internal server error
    """
    try:
        connection = get_db_connection()
        cursor = connection.cursor(cursor_factory=RealDictCursor)
        cursor.execute("SELECT * FROM book")
        result = cursor.fetchall()
        return jsonify(result), 200
    except OperationalError:
        return jsonify({"error": "Database unavailable"}), 503
    except DatabaseError as e:
        return jsonify({"error": "Database query failed", "details": str(e)}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'connection' in locals(): connection.close()

@app.route('/create', methods=['POST'])
@jwt_required()
def create_books():
    """
    Create a new book
    ---
    tags:
      - Books
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - publisher
            - name
            - date
            - cost
          properties:
            publisher:
              type: string
            name:
              type: string
            date:
              type: string
              format: date
              example: "2025-10-09"
            cost:
              type: number
              example: 199.99
    responses:
      201:
        description: Book created successfully
      400:
        description: Invalid input or constraint violation
      503:
        description: Database unavailable
    """
    try:
        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400
        new_book = request.get_json()
        validation_error = validate_book_data(new_book)
        if validation_error:
            return jsonify({"error": validation_error}), 400

        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO book (publisher, name, date, cost) VALUES (%s, %s, %s, %s)",
            (new_book['publisher'], new_book['name'], new_book['date'], new_book['cost'])
        )
        connection.commit()
        return jsonify({"message": "Book created successfully", "data": new_book}), 201
    except IntegrityError:
        return jsonify({"error": "Constraint violation (duplicate or null field)"}), 400
    except DataError:
        return jsonify({"error": "Invalid data type or value"}), 400
    except OperationalError:
        return jsonify({"error": "Database unavailable"}), 503
    except Exception as e:
        return jsonify({"error": "Internal Server Error", "details": str(e)}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'connection' in locals(): connection.close()

@app.route('/update/<int:id>', methods=['PUT'])
@jwt_required()
def update_book(id):
    """
    Update a book by ID
    ---
    tags:
      - Books
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: ID of the book to update
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            publisher:
              type: string
            name:
              type: string
            date:
              type: string
              format: date
            cost:
              type: number
    responses:
      200:
        description: Book updated successfully
      400:
        description: Invalid data
      404:
        description: Book not found
      503:
        description: Database unavailable
    """
    try:
        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400
        updated_book = request.get_json()
        validation_error = validate_book_data(updated_book)
        if validation_error:
            return jsonify({"error": validation_error}), 400

        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute(
            "UPDATE book SET publisher=%s, name=%s, date=%s, cost=%s WHERE id=%s",
            (updated_book['publisher'], updated_book['name'], updated_book['date'], updated_book['cost'], id)
        )
        if cursor.rowcount == 0:
            return jsonify({"error": "Book not found"}), 404

        connection.commit()
        return jsonify({"message": "Book updated successfully", "data": updated_book}), 200
    except IntegrityError:
        return jsonify({"error": "Constraint violation"}), 400
    except OperationalError:
        return jsonify({"error": "Database unavailable"}), 503
    except Exception as e:
        return jsonify({"error": "Internal Server Error", "details": str(e)}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'connection' in locals(): connection.close()

@app.route('/delete/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_book(id):
    """
    Delete a book by ID
    ---
    tags:
      - Books
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: ID of the book to delete
    responses:
      200:
        description: Book deleted successfully
      404:
        description: Book not found
      503:
        description: Database unavailable
    """
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("DELETE FROM book WHERE id=%s", (id,))
        if cursor.rowcount == 0:
            return jsonify({"error": "Book not found"}), 404
        connection.commit()
        return jsonify({"message": "Book deleted successfully"}), 200
    except OperationalError:
        return jsonify({"error": "Database unavailable"}), 503
    except Exception as e:
        return jsonify({"error": "Internal Server Error", "details": str(e)}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'connection' in locals(): connection.close()

#changes----------------------------------------------------- 
@app.route('/search', methods=['GET'])
def search_books():
    """
    Search books by id, name, publisher, or cost
    ---
    tags:
      - Books
    parameters:
      - name: keyword
        in: query
        type: string
        required: false
        description: Keyword to search in id, name, publisher, or cost
    responses:
      200:
        description: Matching books found
      400:
        description: Invalid search query
      503:
        description: Database unavailable
    """
    try:
        keyword = request.args.get('keyword', '').strip()  # get ?keyword= from URL
        connection = get_db_connection()
        cursor = connection.cursor(cursor_factory=RealDictCursor)

        if not keyword:
            cursor.execute("SELECT * FROM book ORDER BY id")
        else:
            # For numeric search (id, cost), check if keyword is a number
            try:
                num = float(keyword)
                search_query = """
                    SELECT * FROM book
                    WHERE id = %s OR cost = %s
                       OR name ILIKE %s OR publisher ILIKE %s
                    ORDER BY id
                """
                like_pattern = f"%{keyword}%"
                cursor.execute(search_query, (num, num, like_pattern, like_pattern))
            except ValueError:
                # keyword is not a number, search only text fields
                search_query = """
                    SELECT * FROM book
                    WHERE name ILIKE %s OR publisher ILIKE %s
                    ORDER BY id
                """
                like_pattern = f"%{keyword}%"
                cursor.execute(search_query, (like_pattern, like_pattern))

        results = cursor.fetchall()
        return jsonify(results), 200

    except OperationalError:
        return jsonify({"error": "Database unavailable"}), 503
    except Exception as e:
        return jsonify({"error": "Internal Server Error", "details": str(e)}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'connection' in locals(): connection.close()


    # --------------------------------------------------------------------

@app.route('/health', methods=['GET'])
def health_check():
    """
    Health check
    ---
    tags:
      - System
    responses:
      200:
        description: API is healthy and database reachable
      503:
        description: Database unreachable
    """
    try:
        conn = get_db_connection()
        conn.close()
        return jsonify({"status": "healthy"}), 200
    except OperationalError:
        return jsonify({"status": "unhealthy", "reason": "Database unreachable"}), 503

# --- App Entry Point ---
if __name__ == '__main__':
    app.run(debug=True)