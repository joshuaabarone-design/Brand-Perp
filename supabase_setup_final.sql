-- Production-Ready Supabase Setup for Multi-Tenant Brand Guidelines Storage
-- 
-- Configuration:
-- - Multi-tenant: Each user sees only their own guidelines
-- - Search: By name (fuzzy) and within guideline content
-- - Scale: Optimized for < 500 records
-- - Access: Authenticated users only
--
-- INSTRUCTIONS:
-- 1. Go to https://app.supabase.com
-- 2. Select your project
-- 3. Navigate to SQL Editor -> New Query
-- 4. Paste this entire script and click "Run"

-- ============================================================================
-- STEP 1: Enable Required Extensions
-- ============================================================================

-- Enable fuzzy text search (for name searches like "Nke" matching "Nike")
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- ============================================================================
-- STEP 2: Create the Brand Guidelines Table
-- ============================================================================

CREATE TABLE IF NOT EXISTS brand_guidelines (
    -- Primary key
    id SERIAL PRIMARY KEY,
    
    -- User ownership (required for multi-tenancy)
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    
    -- Core data
    name VARCHAR(255) NOT NULL,
    guidelines JSONB NOT NULL,
    brand_info JSONB,
    
    -- Timestamps (timezone-aware)
    created_at TIMESTAMPTZ DEFAULT NOW() NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT NOW() NOT NULL,
    
    -- Constraints
    CONSTRAINT name_not_empty CHECK (char_length(name) > 0)
);

-- ============================================================================
-- STEP 3: Create Optimized Indexes
-- ============================================================================

-- Index for user-specific queries (most common query pattern)
-- This makes loading "my guidelines" very fast
CREATE INDEX IF NOT EXISTS idx_brand_guidelines_user_created 
ON brand_guidelines(user_id, created_at DESC);

-- Index for fuzzy name search (e.g., searching "nike" finds "Nike 2025")
-- Uses trigram matching for typo-tolerance
CREATE INDEX IF NOT EXISTS idx_brand_guidelines_name_trgm 
ON brand_guidelines USING gin (lower(name) gin_trgm_ops);

-- Index for searching within guideline content
-- Enables queries like: find guidelines where guidelines contains 'blue'
CREATE INDEX IF NOT EXISTS idx_brand_guidelines_content 
ON brand_guidelines USING gin (guidelines jsonb_path_ops);

-- Index for searching within brand info
-- Enables queries like: find guidelines where brand_info.industry = 'Tech'
CREATE INDEX IF NOT EXISTS idx_brand_guidelines_brand_info 
ON brand_guidelines USING gin (brand_info jsonb_path_ops);

-- ============================================================================
-- STEP 4: Auto-Update Timestamp Trigger
-- ============================================================================

-- Function to automatically update the updated_at column
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger that calls the function before any UPDATE
CREATE TRIGGER update_brand_guidelines_updated_at
    BEFORE UPDATE ON brand_guidelines
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- STEP 5: Row Level Security (RLS) Policies
-- ============================================================================

-- Enable RLS on the table
ALTER TABLE brand_guidelines ENABLE ROW LEVEL SECURITY;

-- Policy: Users can only SELECT their own guidelines
CREATE POLICY "Users can view their own guidelines" 
ON brand_guidelines 
FOR SELECT 
TO authenticated
USING (auth.uid() = user_id);

-- Policy: Users can only INSERT guidelines for themselves
CREATE POLICY "Users can create their own guidelines" 
ON brand_guidelines 
FOR INSERT 
TO authenticated
WITH CHECK (auth.uid() = user_id);

-- Policy: Users can only UPDATE their own guidelines
CREATE POLICY "Users can update their own guidelines" 
ON brand_guidelines 
FOR UPDATE 
TO authenticated
USING (auth.uid() = user_id)
WITH CHECK (auth.uid() = user_id);

-- Policy: Users can only DELETE their own guidelines
CREATE POLICY "Users can delete their own guidelines" 
ON brand_guidelines 
FOR DELETE 
TO authenticated
USING (auth.uid() = user_id);

-- ============================================================================
-- STEP 6: Table and Column Documentation
-- ============================================================================

COMMENT ON TABLE brand_guidelines IS 
'Multi-tenant storage for brand guidelines. Each user can save, search, and manage their own brand guideline sets.';

COMMENT ON COLUMN brand_guidelines.user_id IS 
'Owner of these guidelines. References auth.users(id). Enforced by RLS policies.';

COMMENT ON COLUMN brand_guidelines.name IS 
'User-friendly name for the guideline set (e.g., "Nike 2025 Rebrand")';

COMMENT ON COLUMN brand_guidelines.guidelines IS 
'JSONB object containing guideline categories: Brand Colors, Typography, Tone of Voice, Visual Style, Logo Usage, Other Guidelines';

COMMENT ON COLUMN brand_guidelines.brand_info IS 
'JSONB object with brand metadata: brand_name, industry, personality';

-- ============================================================================
-- VERIFICATION QUERY (Optional - Run this to verify setup)
-- ============================================================================

-- Uncomment and run this to verify your setup:
-- SELECT 
--     tablename,
--     indexname,
--     indexdef
-- FROM pg_indexes 
-- WHERE tablename = 'brand_guidelines'
-- ORDER BY indexname;

-- ============================================================================
-- DONE! Your database is now ready for production use.
-- ============================================================================
