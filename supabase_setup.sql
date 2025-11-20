-- Supabase Setup for Brand Guidelines Storage
-- Run this SQL in your Supabase dashboard: https://app.supabase.com
-- Go to: Your Project -> SQL Editor -> New Query
-- Paste this SQL and click "Run"

CREATE TABLE IF NOT EXISTS brand_guidelines (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    guidelines JSONB NOT NULL,
    brand_info JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Optional: Add an index for faster queries
CREATE INDEX IF NOT EXISTS idx_brand_guidelines_created_at ON brand_guidelines(created_at DESC);

-- Enable Row Level Security (RLS) for security
ALTER TABLE brand_guidelines ENABLE ROW LEVEL SECURITY;

-- Create a policy that allows all operations (adjust as needed for your security requirements)
CREATE POLICY "Allow all operations on brand_guidelines" 
ON brand_guidelines 
FOR ALL 
USING (true) 
WITH CHECK (true);
