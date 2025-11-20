# GPT Agent Builder - Supabase Setup Guide

This guide will help you set up Supabase for the GPT Agent Builder application.

## What You'll Get

The GPT Agent Builder uses Supabase for:
- **Storage**: Upload and manage Word documents (.docx, .doc)
- **Database**: Save AI agent configurations (system prompts, input schemas)
- **Authentication**: Multi-tenant access with email/password login

## Quick Setup (5 minutes)

### Step 1: Create a Supabase Project

1. Go to [supabase.com](https://supabase.com)
2. Click "Start your project" (or "New Project" if you have an account)
3. Sign up or log in
4. Create a new project:
   - Choose a project name (e.g., "GPT Agent Builder")
   - Create a strong database password (save it!)
   - Select a region close to you
   - Click "Create new project"
5. Wait ~2 minutes for your project to be ready

### Step 2: Run the SQL Setup

1. In your Supabase dashboard, click **SQL Editor** in the left sidebar
2. Click **New query**
3. Copy the entire contents of `agent_builder_supabase_setup.sql`
4. Paste it into the SQL Editor
5. Click **Run** (or press Ctrl+Enter)
6. You should see "Success. No rows returned" - this is correct!

### Step 3: Enable Email Authentication

1. In Supabase dashboard, go to **Authentication** → **Providers**
2. Find **Email** in the list
3. Toggle it **ON** if not already enabled
4. (Optional) Customize email templates under **Authentication** → **Email Templates**
5. Click **Save**

### Step 4: Get Your Credentials

1. In Supabase dashboard, go to **Settings** → **API**
2. Copy these two values:
   - **Project URL** (looks like: `https://xxxxx.supabase.co`)
   - **anon public** key (under "Project API keys")

### Step 5: Add Credentials to Replit

1. In your Replit project, open the **Secrets** tool (🔒 icon or Tools → Secrets)
2. Add two new secrets:
   - Key: `SUPABASE_URL`, Value: *paste your Project URL*
   - Key: `SUPABASE_KEY`, Value: *paste your anon public key*
3. Your app will automatically use these credentials

## What Was Created

### Database Table: `agents`

Stores AI agent configurations with these fields:

| Column | Type | Description |
|--------|------|-------------|
| id | BIGSERIAL | Unique identifier (auto-generated) |
| user_id | UUID | Links to authenticated user (automatic) |
| name | TEXT | Agent name (from document name) |
| document_name | TEXT | Original Word document filename |
| analysis | TEXT | AI-generated document analysis |
| system_prompt | TEXT | Final system prompt for the agent |
| input_schema | JSONB | JSON schema for user inputs |
| document_content | TEXT | Extracted document text (first 5000 chars) |
| created_at | TIMESTAMPTZ | When the agent was created |
| updated_at | TIMESTAMPTZ | Last update time (auto-maintained) |

### Storage Bucket: `BrandPerp Agent`

Stores Word documents (.docx, .doc files) uploaded by users.

### Security Features

**Row-Level Security (RLS)**:
- Each user can only see, edit, and delete their own agents
- User isolation enforced at the database level
- Even if application code has bugs, users can't access each other's data

**Storage Policies**:
- Authenticated users can upload documents to their own folder
- Each user can only access their own uploaded files
- Files are organized by user ID automatically

### Performance Optimizations

- **Indexes** on user_id, created_at, and name for fast queries
- **GIN index** on input_schema for efficient JSONB searches
- **Auto-update trigger** maintains updated_at timestamps
- Queries are optimized for < 50 agents per user

## Using the Application

### First-Time Users

1. Run the GPT Agent Builder app
2. In the sidebar, you'll see authentication options
3. Choose **Sign Up** to create an account
4. Enter your email and a password (minimum 6 characters)
5. Check your email for a verification link
6. Click the verification link
7. Return to the app and **Log In** with your credentials

### What You Can Do

**Without Login** (Public Features):
- Upload Word documents
- Analyze documents with AI
- Generate agent configurations
- Preview system prompts and input schemas

**With Login** (Persistent Features):
- Save agent configurations to database
- Load previously saved agents
- Delete old agents
- Access your agents from any device

## Troubleshooting

### "Failed to connect to Supabase"

**Solution**: Check that SUPABASE_URL and SUPABASE_KEY are correctly set in Replit Secrets.

### "Database table not found"

**Solution**: Make sure you ran the SQL setup script in Step 2.

### "Authentication error"

**Solution**: 
1. Verify email authentication is enabled (Step 3)
2. Make sure you verified your email after signup
3. Try logging out and logging back in

### "Storage bucket not found"

**Solution**: The SQL script should have created it. Check the Supabase **Storage** section to verify the "BrandPerp Agent" bucket exists.

### "Row-level security policy violation"

**Solution**: You're not logged in. Sign up or log in to save/load agents.

## Multi-Tenant Architecture

This setup ensures complete data isolation:

1. **User A** signs up → creates account with user_id: `abc123`
2. **User B** signs up → creates account with user_id: `xyz789`
3. User A saves agents → stored with user_id: `abc123`
4. User B saves agents → stored with user_id: `xyz789`
5. When User A loads agents → only sees agents with user_id: `abc123`
6. When User B loads agents → only sees agents with user_id: `xyz789`

This is enforced at three levels:
- **UI**: Application code filters by user
- **Application**: Functions verify authentication
- **Database**: RLS policies enforce isolation

## Need Help?

- **Supabase Docs**: [supabase.com/docs](https://supabase.com/docs)
- **SQL Editor**: Test queries in Supabase dashboard
- **Table Editor**: View your data in Supabase dashboard
- **Storage**: Check uploaded files in Supabase dashboard

## Ready to Go!

Your GPT Agent Builder is now configured with:
- ✅ Secure authentication
- ✅ Multi-tenant database
- ✅ File storage
- ✅ Data isolation
- ✅ Automatic backups (via Supabase)

Start building AI agents!
