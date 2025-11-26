# Market Branding Agent

## Overview
This project is an AI-powered branding and marketing consultation platform. The **Market Branding Agent** offers AI-powered branding consultation, visual asset generation (logos, color palettes, mood boards), brand consistency analysis, comprehensive brand guideline creation, and persistent storage of brand guidelines via Supabase with multi-tenant authentication. The application utilizes GPT-4o for chat consultation and brand analysis, and gpt-image-1 for visual asset generation. The vision is to provide professional AI tools for businesses to enhance their branding with expert guidance and visual assets.

## Recent Changes (Nov 21, 2025)
**Bug Fixes**:
- **Authentication State**: Resolved session state conflicts and ensured current_user persists correctly across login/logout
- **Chat Flow**: Removed problematic st.rerun() calls that caused recursive page refreshes; messages now display immediately
- **API Resilience**: Added retry logic with exponential backoff (3 attempts, 2-10s delay) to both chat and image generation
- **System Prompt Handling**: Fixed chat_with_agent to only include system prompts when they're not empty, preventing malformed message arrays
- **Agent Auto-Load State**: Fixed session state persistence bug preventing auto-loading after login

**New Features**:
- **Custom Agent Loading**: Users can now load agents created in the Agent Builder app
  - New "Agent Configuration" section in sidebar shows current agent details
  - "Load Custom Agent" expander (visible when logged in) lists all user's agents from Supabase
  - Select and load custom agents or reset to default with one click
  - Multi-tenant security enforced at both application and database levels (user_id filtering + RLS policies)
  - Loading an agent clears chat history and updates the agent configuration
- **Auto-Load Custom Agent**: App automatically loads configured agent on startup for authenticated users
  - Default agent: "NeuroSemiotic Brand Architect" (configurable via `DEFAULT_AGENT_NAME` env var)
  - Seamless fallback to default "WP Branding Agent" if configured agent not found or user not logged in
  - Agent state resets on login/logout to ensure correct agent is loaded
  - Function `load_agent_by_name()` queries agents by name for auto-loading
  - **Pushed Updates**: Change `DEFAULT_AGENT_NAME` environment variable to switch default agent without code changes

## Application Structure
- **branding_agent.py**: Main Market Branding Agent application (deployment entry point)

## User Preferences
Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit for all web user interfaces.
- **Visualization**: Plotly (Express and Graph Objects) for interactive data charts and dashboards.
- **UI/UX**: Features a wide layout and custom page configurations for enhanced data visualization and branding.

### Backend Architecture
- **Language**: Python.
- **Data Processing**: Pandas and NumPy are used for data manipulation and analysis.
- **AI Integration**: Utilizes the OpenAI client for all AI-powered functionalities.
- **Resilience**: The Tenacity library implements robust retry logic with exponential backoff for API calls, specifically handling rate limits to ensure reliability.

### Design Patterns
- **Retry Pattern**: Implements a decorator-based retry mechanism with exponential backoff for API calls, especially for OpenAI, to mitigate transient failures like rate limits.
- **Environment-based Configuration**: API keys and sensitive credentials are managed via environment variables for security and deployment flexibility.
- **Defense-in-Depth Security**: Three-layer authentication architecture ensures secure multi-tenant data access:
  - **Layer 1 (UI)**: Button handlers verify authentication before allowing database operations
  - **Layer 2 (Application)**: All database functions (`save_brand_guidelines`, `load_brand_guidelines`, `search_brand_guidelines`, `delete_brand_guidelines`) independently verify user authentication via `supabase.auth.get_user()`
  - **Layer 3 (Database)**: Row-Level Security (RLS) policies enforce user isolation at the database level, ensuring users can only access their own data even if application checks fail

### AI Model Configuration
- **Model Versions**: GPT-5 is explicitly hardcoded for consistent AI responses across applications. GPT-4o and gpt-image-1 are also used.
- **Rationale**: Ensures consistent behavior and feature availability. Model changes require explicit user requests.

### Technical Implementations
- **Market Branding Agent**:
    - **Chat Consultation**: Employs GPT-4o, maintaining conversation context for branding advice.
    - **Image Generation**: Uses `gpt-image-1` for generating visual assets (logos, mood boards) with various size options and session-based storage.
    - **Brand Fluency Review**: Leverages GPT-4o with vision capabilities to analyze uploaded images against user-defined brand guidelines, providing a fluency score and detailed feedback.
    - **AI Brand Guideline Builder**: GPT-4o generates comprehensive brand guidelines based on user input, structured into editable categories, using JSON response formatting for structured output. Users can provide custom directions to guide the AI (e.g., color preferences, tone requirements, what to emphasize or avoid).
    - **Authentication System**: Email/password authentication via Supabase Auth with signup, login, and logout functionality displayed in sidebar. Session state management tracks logged-in users throughout their session.
    - **UX Design**: Clear distinction between temporary local saves ("Save Changes (Local)" for session state) and permanent database saves ("Save to Database" requiring authentication). Users receive clear guidance messages directing them to authenticate when needed.
    - **Brand Guidelines Storage**: Multi-tenant persistent storage of brand guidelines in Supabase database with save/load/delete/search functionality. Each user can only access their own guidelines, enforced by three-layer security (UI checks, application-level authentication verification in all database functions, and database RLS policies). Stores guidelines as JSONB for flexible data structure with full-text search capabilities. Requires one-time database table creation using `supabase_setup_final.sql` with proper user authentication configured in Supabase dashboard.
    - **Custom Agent Integration**: Loads custom agents created in the Agent Builder app from Supabase "agents" table. Features include:
      - Lists all agents belonging to the current user (filtered by user_id)
      - Loads agent configuration including name, system prompt, and input schema
      - Multi-tenant security via application-level user_id filtering plus database RLS policies
      - Clear UI in sidebar showing current agent and allowing easy switching
      - Automatic chat history reset when switching agents
- **GPT Agent Builder**:
    - **Document Analysis**: Reads and analyzes Word documents (`.docx`) using `python-docx`.
    - **External Source Analysis**: Extracts and processes URLs from documents, fetching and analyzing content from external web pages using `requests`, `BeautifulSoup4`, and `lxml`. This feature includes robust security measures against various network attacks (e.g., DNS rebinding, private network access) but is disabled by default.
    - **Agent Configuration Storage**: Stores generated AI agent configurations (system prompts, input schemas) in a Supabase database.

### System Design Choices
- **Modularity**: Applications are structured as distinct Streamlit apps within the repository.
- **Scalability**: Designed to integrate with external AI services and cloud databases.

## External Dependencies

### Third-Party Services
- **OpenAI API**: The core AI service provider for natural language processing, image generation, and vision capabilities. Supports custom base URLs and structured JSON responses.
- **Supabase**: Used for backend services with Row-Level Security for multi-tenancy:
    - **Market Branding Agent**: 
        - **Authentication**: Email/password authentication via Supabase Auth. Users must create an account and verify their email before accessing database features.
        - **Storage**: Stores brand guidelines in the "brand_guidelines" table with JSONB columns.
        - **Multi-tenant Architecture**: Each authenticated user accesses only their own guidelines via three-layer security:
          - UI layer checks authentication before enabling database operations
          - Application layer: All database functions verify `supabase.auth.get_user()` before executing
          - Database layer: RLS policies enforce user isolation (`auth.uid() = user_id`)
        - **Full-text Search**: pg_trgm extension enables fuzzy name search and JSONB GIN indexes enable content search.
        - **Auto-update Triggers**: Maintain updated_at timestamps automatically.
    - **GPT Agent Builder**: 
        - **Storage**: Hosts Word documents in the "BrandPerp Agent" bucket.
        - **Database**: Stores AI agent configurations in the "agents" table.

### Python Libraries
- **streamlit**: For building interactive web applications.
- **pandas**, **numpy**: For data manipulation and numerical operations.
- **plotly**: For creating interactive data visualizations.
- **openai**: Official client library for interacting with OpenAI APIs.
- **tenacity**: For adding retry capabilities to unreliable operations.
- **supabase**: Python client for Supabase integration.
- **python-docx**: For reading and extracting content from `.docx` files.
- **requests**: For making HTTP requests, particularly for fetching external web content.
- **beautifulsoup4**, **lxml**: For parsing and extracting information from HTML and XML content.

### Configuration Requirements
- `AI_INTEGRATIONS_OPENAI_API_KEY`: OpenAI API key.
- `AI_INTEGRATIONS_OPENAI_BASE_URL`: Optional custom OpenAI API endpoint.
- `SUPABASE_URL`: Supabase project URL.
- `SUPABASE_KEY`: Supabase API key.