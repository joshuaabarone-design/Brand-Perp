-- Enhanced Supabase Setup for Brand Guidelines Storage
-- Run this SQL in your Supabase dashboard: https://app.supabase.com
-- Go to: Your Project -> SQL Editor -> New Query
-- Paste this SQL and click "Run"

-- Enable extensions for advanced features (if not already enabled)
CREATE EXTENSION IF NOT EXISTS pg_trgm;  -- For fuzzy text search

-- Create the main table
CREATE TABLE IF NOT EXISTS brand_guidelines (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    guidelines JSONB NOT NULL,
    brand_info JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),  -- Better than TIMESTAMP (timezone-aware)
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Add index for date-based queries (already ordered DESC for newest-first)
CREATE INDEX IF NOT EXISTS idx_brand_guidelines_created_at 
ON brand_guidelines(created_at DESC);

-- Add index for name searches (case-insensitive)
CREATE INDEX IF NOT EXISTS idx_brand_guidelines_name_trgm 
ON brand_guidelines USING gin (lower(name) gin_trgm_ops);

-- Add GIN index on JSONB for fast queries on guideline content
CREATE INDEX IF NOT EXISTS idx_brand_guidelines_guidelines 
ON brand_guidelines USING gin (guidelines);

-- Add GIN index on brand_info for filtering by brand properties
CREATE INDEX IF NOT EXISTS idx_brand_guidelines_brand_info 
ON brand_guidelines USING gin (brand_info);

-- Auto-update the updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_brand_guidelines_updated_at
    BEFORE UPDATE ON brand_guidelines
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Enable Row Level Security
ALTER TABLE brand_guidelines ENABLE ROW LEVEL SECURITY;

-- OPTION 1: Single-tenant policy (if only you use this app)
-- Uncomment this if it's just for you:
-- CREATE POLICY "Allow all operations for authenticated users" 
-- ON brand_guidelines 
-- FOR ALL 
-- TO authenticated
-- USING (true) 
-- WITH CHECK (true);

-- OPTION 2: Multi-tenant policy (if multiple users, each sees only their data)
-- Uncomment this if you want user isolation:
-- First, add a user_id column:
-- ALTER TABLE brand_guidelines ADD COLUMN IF NOT EXISTS user_id UUID REFERENCES auth.users(id);
-- CREATE INDEX IF NOT EXISTS idx_brand_guidelines_user_id ON brand_guidelines(user_id);
-- 
-- Then create the policy:
-- CREATE POLICY "Users can only access their own guidelines" 
-- ON brand_guidelines 
-- FOR ALL 
-- TO authenticated
-- USING (auth.uid() = user_id)
-- WITH CHECK (auth.uid() = user_id);

-- OPTION 3: Public access (current approach - use for development only)
-- This allows all operations without authentication checks
CREATE POLICY "Allow all operations on brand_guidelines" 
ON brand_guidelines 
FOR ALL 
USING (true) 
WITH CHECK (true);

-- Optional: Add helpful comments to the table
COMMENT ON TABLE brand_guidelines IS 'Stores brand guidelines with flexible JSONB structure';
COMMENT ON COLUMN brand_guidelines.guidelines IS 'Brand guideline content (colors, typography, tone, etc.)';
COMMENT ON COLUMN brand_guidelines.brand_info IS 'Brand metadata (name, industry, personality)';
