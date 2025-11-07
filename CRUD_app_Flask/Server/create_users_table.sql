-- User Authentication Database Migration Script
-- Execute this script to add user authentication to existing Flask CRUD App

-- Connect to the existing database
\c flask_demo;

-- Create the users table with all required fields and constraints
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

-- Insert sample test users for development (passwords are 'password123')
-- Password hash generated using werkzeug.security with method='pbkdf2:sha256'
INSERT INTO users (username, email, password_hash) VALUES
('testuser', 'test@example.com', 'pbkdf2:sha256:600000$salt123$hash_placeholder_will_be_generated_by_app'),
('admin', 'admin@example.com', 'pbkdf2:sha256:600000$salt456$hash_placeholder_will_be_generated_by_app')
ON CONFLICT (username) DO NOTHING;

-- Display the created table structure
\d users;

-- Show sample data
SELECT id, username, email, created_at FROM users;

-- Display success message
\echo 'Users table created successfully!'
\echo 'Table: users'
\echo 'Indexes: idx_users_username, idx_users_email'
\echo 'Note: Sample users have placeholder password hashes - use the app to create real users'