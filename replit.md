# Market Branding Agent

## Overview
This project is an AI-powered branding and marketing consultation platform. The **Market Branding Agent** offers AI-powered branding consultation, visual asset generation (logos, color palettes, mood boards), brand consistency analysis, comprehensive brand guideline creation, and persistent storage of brand guidelines via Supabase with Replit Auth for authentication. The application utilizes GPT-4o for chat consultation and brand analysis, and gpt-image-1 for visual asset generation. The vision is to provide professional AI tools for businesses to enhance their branding with expert guidance and visual assets.

## Recent Changes (Nov 26, 2025)
**Authentication Migration**:
- **Replit Auth Integration**: Replaced Supabase Auth with Replit Auth for seamless authentication
  - Uses `st.context.headers` to read Replit user headers (X-Replit-User-Id, X-Replit-User-Name)
  - Login button embeds Replit Auth script from `https://auth.util.repl.co/script.js`
  - No email/password forms - users authenticate with their Replit account
  - Session state tracks logged-in users via `st.session_state.current_user`
- **Multi-tenant Isolation**: Updated all database functions to use Replit user IDs
  - Application-level filtering with `.eq('user_id', user_id)` on all Supabase queries
  - Supabase still stores data but no longer handles authentication

**Previous Changes (Nov 21, 2025)**:
- **Bug Fixes**: Fixed session state conflicts, chat flow issues, API resilience
- **Custom Agent Loading**: Users can load agents created in Agent Builder app
- **Auto-Load Custom Agent**: App automatically loads configured agent on startup
  - Default agent: "NeuroSemiotic Brand Architect" (configurable via `DEFAULT_AGENT_NAME` env var)
  - Seamless fallback to default "WP Branding Agent" if configured agent not found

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
- **Multi-Tenant Security**: Two-layer authentication architecture ensures secure data access:
  - **Layer 1 (UI)**: Button handlers verify Replit authentication before allowing database operations
  - **Layer 2 (Application)**: All database functions independently verify `st.session_state.current_user` and filter queries by user_id

### AI Model Configuration
- **Model Versions**: GPT-4o for chat and vision, gpt-image-1 for image generation.
- **Rationale**: Ensures consistent behavior and feature availability. Model changes require explicit user requests.

### Technical Implementations
- **Market Branding Agent**:
    - **Chat Consultation**: Employs GPT-4o, maintaining conversation context for branding advice.
    - **Image Generation**: Uses `gpt-image-1` for generating visual assets (logos, mood boards) with various size options and session-based storage.
    - **Brand Fluency Review**: Leverages GPT-4o with vision capabilities to analyze uploaded images against user-defined brand guidelines, providing a fluency score and detailed feedback.
    - **AI Brand Guideline Builder**: GPT-4o generates comprehensive brand guidelines based on user input, structured into editable categories, using JSON response formatting for structured output. Users can provide custom directions to guide the AI (e.g., color preferences, tone requirements, what to emphasize or avoid).
    - **Authentication System**: Replit Auth integration via `st.context.headers` to read Replit user info. Login button uses embedded script from `https://auth.util.repl.co/script.js`. Session state management tracks logged-in users throughout their session.
    - **UX Design**: Clear distinction between temporary local saves ("Save Changes (Local)" for session state) and permanent database saves ("Save to Database" requiring authentication). Users receive clear guidance messages directing them to authenticate when needed.
    - **Brand Guidelines Storage**: Multi-tenant persistent storage of brand guidelines in Supabase database with save/load/delete/search functionality. Each user can only access their own guidelines, enforced by application-level user_id filtering. Stores guidelines as JSONB for flexible data structure with full-text search capabilities.
    - **Custom Agent Integration**: Loads custom agents created in the Agent Builder app from Supabase "agents" table. Features include:
      - Lists all agents belonging to the current user (filtered by user_id)
      - Loads agent configuration including name, system prompt, and input schema
      - Multi-tenant security via application-level user_id filtering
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
- **Replit Auth**: Handles user authentication via HTTP headers (X-Replit-User-Id, X-Replit-User-Name). Users authenticate with their Replit account - no separate signup required.
- **Supabase**: Used for data storage only (authentication handled by Replit Auth):
    - **Market Branding Agent**: 
        - **Storage**: Stores brand guidelines in the "brand_guidelines" table with JSONB columns.
        - **Multi-tenant Architecture**: Each authenticated user accesses only their own guidelines via application-level filtering by user_id.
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
- **supabase**: Python client for Supabase data storage.
- **python-docx**: For reading and extracting content from `.docx` files.
- **requests**: For making HTTP requests, particularly for fetching external web content.
- **beautifulsoup4**, **lxml**: For parsing and extracting information from HTML and XML content.

### Configuration Requirements
- `AI_INTEGRATIONS_OPENAI_API_KEY`: OpenAI API key.
- `AI_INTEGRATIONS_OPENAI_BASE_URL`: Optional custom OpenAI API endpoint.
- `SUPABASE_URL`: Supabase project URL.
- `SUPABASE_KEY`: Supabase API key.
- `DEFAULT_AGENT_NAME`: Optional default agent name for auto-loading (default: "NeuroSemiotic Brand Architect").
