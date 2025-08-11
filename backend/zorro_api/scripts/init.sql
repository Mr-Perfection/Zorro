-- Initialize database for Zorro API
-- This script runs when the PostgreSQL container is first created

-- Create database if it doesn't exist (handled by POSTGRES_DB env var)
-- Additional initialization can be added here

-- Example: Create extensions if needed
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Create schema if needed
CREATE SCHEMA IF NOT EXISTS public;

-- Grant permissions
GRANT ALL ON SCHEMA public TO postgres;
GRANT ALL ON SCHEMA public TO public;

-- Any additional initialization SQL can be added here
-- Tables will be created by Alembic migrations