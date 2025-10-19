-- Initialize database for MyAPI
-- This script runs when the PostgreSQL container starts for the first time

-- Create additional database for testing if needed
-- CREATE DATABASE myapi_test;

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE myapi TO myapi_user;

-- Set timezone
SET timezone = 'UTC';