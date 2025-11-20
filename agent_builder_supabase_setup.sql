-- Supabase Setup for GPT Agent Builder
-- Run this SQL in your Supabase SQL Editor to set up the database and storage

-- ============================================
-- 1. CREATE STORAGE BUCKET
-- ============================================
-- Create a storage bucket for Word documents
INSERT INTO storage.buckets (id, name, public)
VALUES ('brandperp-agent', 'BrandPerp Agent', false)
ON CONFLICT (id) DO NOTHING;

-- ============================================
-- 2. CREATE AGENTS TABLE
-- ============================================
CREATE TABLE IF NOT EXISTS public.agents (
    id BIGSERIAL PRIMARY KEY,
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    document_name TEXT NOT NULL,
    analysis TEXT,
    system_prompt TEXT NOT NULL,
    input_schema JSONB DEFAULT '[]'::jsonb,
    document_content TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- 3. CREATE INDEXES FOR PERFORMANCE
-- ============================================
-- Index on user_id for fast filtering
CREATE INDEX IF NOT EXISTS idx_agents_user_id ON public.agents(user_id);

-- Index on created_at for sorting
CREATE INDEX IF NOT EXISTS idx_agents_created_at ON public.agents(created_at DESC);

-- Index on name for searching
CREATE INDEX IF NOT EXISTS idx_agents_name ON public.agents(name);

-- GIN index on input_schema for JSONB queries
CREATE INDEX IF NOT EXISTS idx_agents_input_schema ON public.agents USING GIN(input_schema);

-- ============================================
-- 4. CREATE AUTO-UPDATE TRIGGER
-- ============================================
-- Function to update the updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger to automatically update updated_at
DROP TRIGGER IF EXISTS update_agents_updated_at ON public.agents;
CREATE TRIGGER update_agents_updated_at
    BEFORE UPDATE ON public.agents
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- 5. ROW-LEVEL SECURITY (RLS) POLICIES
-- ============================================
-- Enable RLS on the agents table
ALTER TABLE public.agents ENABLE ROW LEVEL SECURITY;

-- Policy: Users can only see their own agents
CREATE POLICY "Users can view their own agents"
    ON public.agents
    FOR SELECT
    USING (auth.uid() = user_id);

-- Policy: Users can insert their own agents
CREATE POLICY "Users can insert their own agents"
    ON public.agents
    FOR INSERT
    WITH CHECK (auth.uid() = user_id);

-- Policy: Users can update their own agents
CREATE POLICY "Users can update their own agents"
    ON public.agents
    FOR UPDATE
    USING (auth.uid() = user_id)
    WITH CHECK (auth.uid() = user_id);

-- Policy: Users can delete their own agents
CREATE POLICY "Users can delete their own agents"
    ON public.agents
    FOR DELETE
    USING (auth.uid() = user_id);

-- ============================================
-- 6. STORAGE BUCKET POLICIES
-- ============================================
-- Policy: Authenticated users can upload files
CREATE POLICY "Authenticated users can upload documents"
    ON storage.objects
    FOR INSERT
    TO authenticated
    WITH CHECK (bucket_id = 'brandperp-agent');

-- Policy: Authenticated users can view their own files
CREATE POLICY "Users can view their own documents"
    ON storage.objects
    FOR SELECT
    TO authenticated
    USING (bucket_id = 'brandperp-agent' AND auth.uid()::text = (storage.foldername(name))[1]);

-- Policy: Authenticated users can update their own files
CREATE POLICY "Users can update their own documents"
    ON storage.objects
    FOR UPDATE
    TO authenticated
    USING (bucket_id = 'brandperp-agent' AND auth.uid()::text = (storage.foldername(name))[1])
    WITH CHECK (bucket_id = 'brandperp-agent' AND auth.uid()::text = (storage.foldername(name))[1]);

-- Policy: Authenticated users can delete their own files
CREATE POLICY "Users can delete their own documents"
    ON storage.objects
    FOR DELETE
    TO authenticated
    USING (bucket_id = 'brandperp-agent' AND auth.uid()::text = (storage.foldername(name))[1]);

-- ============================================
-- SETUP COMPLETE
-- ============================================
-- Your GPT Agent Builder database is ready!
-- 
-- Next steps:
-- 1. Enable Email Authentication in Supabase Dashboard:
--    - Go to Authentication > Providers
--    - Enable Email provider
--    - Configure email templates as needed
-- 
-- 2. Get your Supabase credentials:
--    - Project URL: Found in Settings > API
--    - Anon/Public Key: Found in Settings > API
-- 
-- 3. Add to your Replit Secrets:
--    - SUPABASE_URL: Your project URL
--    - SUPABASE_KEY: Your anon/public key
