#!/usr/bin/env python3
"""
Database migration script to create users table for authentication
"""
import psycopg2
from psycopg2 import OperationalError, IntegrityError
import os

# Database configuration (same as in app.py)
db_config = {
    'host': 'localhost',
    'user': 'postgres',
    'password': 'password123',
    'dbname': 'flask_demo'
}

def create_users_table():
    """Create users table with proper schema and indexes"""
    try:
        # Connect to database
        connection = psycopg2.connect(**db_config)
        cursor = connection.cursor()
        
        print("Connected to PostgreSQL database successfully")
        
        # Create users table
        create_table_query = """
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            username VARCHAR(80) UNIQUE NOT NULL,
            email VARCHAR(120) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        
        cursor.execute(create_table_query)
        print("✓ Users table created successfully")
        
        # Create indexes for better performance
        try:
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);")
            print("✓ Database indexes created successfully")
        except Exception as e:
            print(f"⚠️  Index creation warning: {e}")
            print("Continuing with migration...")
        
        # Commit changes
        connection.commit()
        
        # Display table structure
        cursor.execute("""
            SELECT column_name, data_type, is_nullable, column_default 
            FROM information_schema.columns 
            WHERE table_name = 'users' 
            ORDER BY ordinal_position;
        """)
        
        columns = cursor.fetchall()
        print("\n📋 Users table structure:")
        print("Column Name | Data Type | Nullable | Default")
        print("-" * 50)
        for col in columns:
            print(f"{col[0]:<12} | {col[1]:<10} | {col[2]:<8} | {col[3] or 'None'}")
        
        print(f"\n🎉 Database migration completed successfully!")
        print("Ready for user authentication implementation")
        
    except OperationalError as e:
        print(f"❌ Database connection failed: {e}")
        print("Please ensure PostgreSQL is running and credentials are correct")
    except Exception as e:
        print(f"❌ Migration failed: {e}")
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'connection' in locals():
            connection.close()

if __name__ == "__main__":
    create_users_table()