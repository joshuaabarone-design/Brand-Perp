# Complete Supabase Setup Guide for Brand Guidelines Storage

## Overview
Your app now has a production-ready, multi-tenant database setup optimized for your specific needs:

- ✅ **Multi-tenant**: Each user sees only their own brand guidelines
- ✅ **Full-text search**: Search by name and within guideline content
- ✅ **Secure**: Row-level security with proper authentication
- ✅ **Optimized**: Fast queries with targeted indexes
- ✅ **Scalable**: Handles up to 500+ brand guideline sets efficiently

---

## Quick Setup (5 Minutes)

### Step 1: Run the SQL Setup Script

1. **Open Supabase Dashboard**
   - Go to: https://app.supabase.com
   - Log in and select your project

2. **Open SQL Editor**
   - In the left sidebar, click **"SQL Editor"**
   - Click **"New Query"** button (green button, top right)

3. **Run the Setup Script**
   - Open the file `supabase_setup_final.sql` in this project
   - Copy the entire contents
   - Paste into the Supabase SQL editor
   - Click **"Run"** (or press Ctrl+Enter / Cmd+Enter)
   - You should see: **"Success. No rows returned"**

4. **Verify the Table Was Created**
   - In the left sidebar, click **"Table Editor"**
   - You should see a new table: **`brand_guidelines`**
   - Click on it to see the columns:
     - `id`, `user_id`, `name`, `guidelines`, `brand_info`, `created_at`, `updated_at`

### Step 2: Authenticate Users

Your Supabase instance needs to have authentication enabled. The app will automatically:
- Get the current user's ID when saving guidelines
- Only show users their own guidelines (enforced by database policies)
- Prevent unauthorized access to other users' data

**Authentication Methods Supported:**
- Email/Password
- Magic Link
- OAuth providers (Google, GitHub, etc.)
- Any authentication method configured in your Supabase project

---

## What Was Created

### Database Table: `brand_guidelines`

| Column | Type | Description |
|--------|------|-------------|
| `id` | Serial | Auto-incrementing unique identifier |
| `user_id` | UUID | Owner of the guidelines (references auth.users) |
| `name` | VARCHAR(255) | Custom name like "Nike 2025 Rebrand" |
| `guidelines` | JSONB | Brand guideline content (colors, typography, etc.) |
| `brand_info` | JSONB | Brand metadata (name, industry, personality) |
| `created_at` | TIMESTAMPTZ | When the guideline was created (auto-set) |
| `updated_at` | TIMESTAMPTZ | When last modified (auto-updated) |

### Indexes Created (For Performance)

1. **`idx_brand_guidelines_user_created`**
   - Speeds up loading "my guidelines" sorted by date
   - Most common query pattern

2. **`idx_brand_guidelines_name_trgm`**
   - Enables fuzzy name search
   - Example: Searching "nke" will find "Nike"
   - Uses PostgreSQL trigram matching

3. **`idx_brand_guidelines_content`**
   - Enables searching within guideline content
   - Example: Find all guidelines mentioning "blue" or "#0066CC"
   - Uses JSONB GIN index

4. **`idx_brand_guidelines_brand_info`**
   - Enables filtering by brand properties
   - Example: Find all guidelines for "Tech" industry

### Security Policies (Row-Level Security)

Four policies ensure data isolation:

1. **SELECT**: Users can only view their own guidelines
2. **INSERT**: Users can only create guidelines for themselves
3. **UPDATE**: Users can only modify their own guidelines
4. **DELETE**: Users can only delete their own guidelines

All policies check: `auth.uid() = user_id`

### Auto-Update Trigger

The `updated_at` timestamp is automatically updated whenever a guideline is modified.

---

## App Features

### 1. Save Brand Guidelines
```python
# Automatically includes current user's ID
save_brand_guidelines(supabase, "Nike 2025", guidelines_dict, brand_info_dict)
```

### 2. Load Your Guidelines
```python
# Only returns YOUR guidelines (filtered by RLS)
# Sorted by newest first
guidelines = load_brand_guidelines(supabase, limit=50, offset=0)
```

### 3. Search Guidelines
```python
# Search by name OR content
# Example: Find guidelines containing "blue"
results = search_brand_guidelines(supabase, "blue", limit=50)
```

### 4. Delete Guidelines
```python
# Can only delete your own guidelines
delete_brand_guidelines(supabase, guideline_id)
```

---

## Example Queries (Advanced)

If you want to query the database directly in Supabase:

### Find guidelines by brand name
```sql
SELECT * FROM brand_guidelines 
WHERE brand_info->>'brand_name' = 'Nike';
```

### Search for color mentions
```sql
SELECT * FROM brand_guidelines 
WHERE guidelines::text ILIKE '%blue%';
```

### Count guidelines per user
```sql
SELECT user_id, COUNT(*) as guideline_count
FROM brand_guidelines
GROUP BY user_id;
```

### Find recently updated guidelines
```sql
SELECT name, updated_at 
FROM brand_guidelines 
WHERE updated_at > NOW() - INTERVAL '7 days'
ORDER BY updated_at DESC;
```

---

## Troubleshooting

### Error: "Could not find the table 'public.brand_guidelines'"
**Solution**: Run the SQL setup script from `supabase_setup_final.sql`

### Error: "You must be logged in to save guidelines"
**Solution**: Ensure Supabase authentication is configured and you're logged in

### Error: "new row violates row-level security policy"
**Solution**: Check that you're authenticated and the user_id matches the logged-in user

### Guidelines from other users are visible
**Solution**: 
1. Verify RLS is enabled: `ALTER TABLE brand_guidelines ENABLE ROW LEVEL SECURITY;`
2. Check policies exist: View in Supabase Dashboard → Authentication → Policies

### Slow search performance
**Solution**: 
1. Ensure you ran the full SQL script (includes indexes)
2. Verify indexes exist in Supabase Dashboard → Database → Indexes
3. For very large datasets (1000+), consider adding more specific indexes

---

## Scaling Beyond 500 Guidelines

If you expect to store more than 500 guidelines per user:

1. **Add Composite Index for Pagination**
   ```sql
   CREATE INDEX idx_brand_guidelines_pagination 
   ON brand_guidelines(user_id, created_at DESC, id);
   ```

2. **Consider Partitioning by Date**
   ```sql
   -- Partition by year for very large datasets
   CREATE TABLE brand_guidelines_2025 PARTITION OF brand_guidelines
   FOR VALUES FROM ('2025-01-01') TO ('2026-01-01');
   ```

3. **Add Archiving Strategy**
   - Move old guidelines to an archive table
   - Keep active table lean

---

## Security Best Practices

✅ **Current Setup (Secure)**
- RLS enabled with user_id checks
- Only authenticated users can access
- Each user sees only their data

❌ **Avoid These**
- Don't disable RLS in production
- Don't use the "allow all" policy from development
- Don't share Supabase service role key

---

## Migration from Simple Setup

If you previously used `supabase_setup.sql` (without user_id):

1. **Add user_id column**
   ```sql
   ALTER TABLE brand_guidelines 
   ADD COLUMN user_id UUID REFERENCES auth.users(id);
   ```

2. **Backfill existing data** (assign to your user)
   ```sql
   UPDATE brand_guidelines 
   SET user_id = 'your-user-id-here';
   ```

3. **Make user_id required**
   ```sql
   ALTER TABLE brand_guidelines 
   ALTER COLUMN user_id SET NOT NULL;
   ```

4. **Enable RLS and add policies**
   - Run the policies section from `supabase_setup_final.sql`

---

## Questions?

- **Supabase Documentation**: https://supabase.com/docs
- **Row Level Security Guide**: https://supabase.com/docs/guides/auth/row-level-security
- **JSONB Indexing**: https://supabase.com/docs/guides/database/json

---

**You're all set!** Your multi-tenant brand guidelines storage is production-ready. 🎉
