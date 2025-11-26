# Brand Forge AI

## Overview
This project is an AI-powered branding and marketing consultation platform. **Brand Forge AI** (formerly Market Branding Agent) offers AI-powered branding consultation, brand research with web/social search, visual asset generation (logos, color palettes, mood boards), brand consistency analysis, comprehensive brand guideline creation, and persistent storage of brand guidelines via Supabase with Replit Auth for authentication. The application utilizes Gemini AI (gemini-2.5-flash) for chat consultation and brand analysis, Grok Aurora (grok-2-image-1212) for visual asset generation, and Perplexity API for brand research. The vision is to provide professional AI tools for businesses to enhance their branding with expert guidance and visual assets.

## Recent Changes (Nov 26, 2025)
**AI Model Switch - Gemini AI + Grok Aurora**:
- Switched from ChatGPT (GPT-4o) to Google Gemini (gemini-2.5-flash) for:
  - Chat consultation
  - Brand fluency analysis (vision)
  - Brand guidelines generation
- Switched from OpenAI gpt-image-1 to Grok Aurora (grok-2-image-1212) for image generation
- Uses Replit AI Integrations for Gemini - no API key required, billed to Replit credits
- Requires XAI_API_KEY for Grok image generation

**Export & Download Features**:
- **Image Downloads**: Download generated images as JPEG files from the Create tab
- **Guidelines Export**: Export brand guidelines as Markdown (.md) or Text (.txt) files
- **Image Gallery Management**: Remove unwanted images from gallery
- **Research Context Indicator**: Visual indicator in Consult tab when brand research is active

**UI Redesign - AgentForge Style**:
- **Modern Dark Theme**: Complete UI overhaul with indigo/purple gradient accents
  - Custom CSS injection via AGENTFORGE_STYLE constant
  - Card-based layouts with hover effects and animations
  - Gradient backgrounds and modern typography
  - Status indicators with animated pulse effects
  - Custom scrollbars and refined input styling

**New Features**:
- **Brand Research Tab**: New Perplexity API integration for web/social brand research
  - Three research types: General Overview, Social Media Focus, Visual Identity
  - Displays citations/sources from web search
  - Research context can be used in consultation
  - Requires PERPLEXITY_API_KEY secret

**Tab Restructure** (5 tabs):
1. **Consult**: Chat with AI branding agent (shows research context when active)
2. **Research**: Brand research using Perplexity API
3. **Create**: Image generation with download and gallery management
4. **Analyze**: Brand fluency analysis with vision
5. **Guidelines**: Brand guidelines builder with export options

**Rebranding**:
- Changed from "Market Branding Agent" to "Brand Forge AI"
- New icon (🔮) and modern branding
- Updated default agent name to "Brand Forge AI"

**Previous Changes**:
- Replit Auth Integration (replaced Supabase Auth)
- Auto-load custom agents from database
- Multi-tenant isolation with user_id filtering

## Application Structure
- **branding_agent.py**: Main Brand Forge AI application (deployment entry point)

## User Preferences
Preferred communication style: Simple, everyday language.
UI preference: Modern AgentForge-style design with dark theme.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit for all web user interfaces.
- **Styling**: Custom CSS with AgentForge-style dark theme (indigo/purple accents)
- **UI/UX**: 
  - Card-based layouts with hover effects
  - Gradient backgrounds and modern typography
  - 5-tab navigation: Consult, Research, Create, Analyze, Guidelines
  - Animated status indicators
  - Download buttons for images and guidelines export

### Backend Architecture
- **Language**: Python.
- **Data Processing**: Pandas and NumPy for data manipulation.
- **AI Integration**: 
  - Gemini client (google-genai) for chat, vision, and guidelines generation
  - Grok/xAI client for image generation (OpenAI SDK compatible)
- **Web Search**: Perplexity API for brand research.
- **Resilience**: Tenacity library for retry logic with exponential backoff.

### Design Patterns
- **Retry Pattern**: Decorator-based retry mechanism with exponential backoff for API calls.
- **Environment-based Configuration**: API keys via environment variables.
- **Multi-Tenant Security**: Two-layer authentication:
  - **Layer 1 (UI)**: Button handlers verify Replit authentication
  - **Layer 2 (Application)**: Database functions filter by user_id

### AI Model Configuration
- **Chat/Guidelines**: Gemini 2.5 Flash (via Replit AI Integrations)
- **Vision Analysis**: Grok Vision (grok-2-vision-1212) via xAI API
- **Image Generation**: Grok Aurora (grok-2-image-1212) via xAI API
- **Web Search**: Perplexity llama-3.1-sonar-small-128k-online

### Technical Implementations
- **Brand Forge AI**:
    - **Chat Consultation**: Gemini 2.5 Flash with conversation context for branding advice
    - **Brand Research**: Perplexity API integration for web/social brand research
      - Three research types: general, social, visual identity
      - Returns citations and sources
      - Research context integrated into consultation with visual indicator
    - **Image Generation**: Grok Aurora (grok-2-image-1212) for visual assets
      - Download as JPEG with base64 decoding
      - Gallery management (view/remove)
    - **Brand Fluency Review**: Grok Vision (grok-2-vision-1212) for image analysis against guidelines
    - **AI Brand Guideline Builder**: Gemini 2.5 Flash generates guidelines with JSON output
    - **Guidelines Export**: Export as Markdown or plain text files
    - **Authentication**: Replit Auth via st.context.headers
    - **Brand Guidelines Storage**: Supabase with multi-tenant user_id filtering
    - **Custom Agent Integration**: Load custom agents from Supabase "agents" table

### System Design Choices
- **Modularity**: Distinct tabs for different features
- **Scalability**: External AI services and cloud databases
- **Modern UI**: AgentForge-style dark theme with cards and animations

## External Dependencies

### Third-Party Services
- **Google Gemini AI**: Chat, vision, and guidelines generation (via Replit AI Integrations)
- **xAI Grok API**: Image generation with Aurora (grok-2-image-1212)
- **Perplexity API**: Brand research web/social search (requires PERPLEXITY_API_KEY)
- **Replit Auth**: User authentication via HTTP headers
- **Supabase**: Data storage for guidelines and agents

### Python Libraries
- **streamlit**: Web application framework
- **google-genai**: Google Gemini AI client
- **requests**: HTTP client for Perplexity API
- **openai**: OpenAI-compatible API client (for Grok image generation)
- **tenacity**: Retry logic
- **supabase**: Supabase client

### Configuration Requirements
- `AI_INTEGRATIONS_GEMINI_API_KEY`: Gemini API key (auto-configured via Replit AI Integrations)
- `AI_INTEGRATIONS_GEMINI_BASE_URL`: Gemini base URL (auto-configured via Replit AI Integrations)
- `XAI_API_KEY`: xAI API key for Grok image generation (required for image features)
- `SUPABASE_URL`: Supabase project URL
- `SUPABASE_KEY`: Supabase API key
- `PERPLEXITY_API_KEY`: Perplexity API key for brand research (optional)
- `DEFAULT_AGENT_NAME`: Optional default agent name for auto-loading
