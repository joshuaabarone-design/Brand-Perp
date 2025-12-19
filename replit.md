# Brand Forge AI

## Overview
This project is an AI-powered branding and marketing consultation platform. **Brand Forge AI** (formerly Market Branding Agent) offers AI-powered branding consultation, brand research, visual asset generation (logos, color palettes, mood boards), brand consistency analysis, comprehensive brand guideline creation, and persistent storage of brand guidelines via Supabase with Replit Auth for authentication. The application utilizes Gemini AI (user-selectable models including gemini-2.5-flash, gemini-2.5-pro, gemini-2.0-flash, etc.) for chat consultation, brand research, and guidelines generation, Grok Vision for brand analysis, and Grok Aurora (grok-2-image-1212) for visual asset generation. The vision is to provide professional AI tools for businesses to enhance their branding with expert guidance and visual assets.

## Recent Changes (Dec 19, 2025)
**AI Generation Directives - Enhanced Template for Image/Video AI**:
- Expanded 20-section template with structured AI-ready fields for image/video generation
- Each key section now includes generation directives:
  - **Identity/Wordmark**: MOOD_KEYWORDS, VISUAL_DNA, IMAGE_PROMPT_BASE, NEGATIVE_PROMPTS
  - **Color Overview**: COLOR_MOOD, LIGHTING_CONDITIONS, COLOR_HARMONY_RULES
  - **Photography**: STYLE_REFERENCE, SHOT_TYPES, LIGHTING_SETUP, ATMOSPHERE_KEYWORDS, TEXTURE_PREFERENCES, IMAGE_PROMPT_TEMPLATE, NEGATIVE_PROMPTS
  - **Motion**: MOTION_STYLE, CAMERA_MOVEMENT, PACING_TEMPO, TRANSITION_STYLES, DURATION_GUIDELINES, VIDEO_PROMPT_TEMPLATE, NEGATIVE_PROMPTS
  - **Social Media**: PLATFORM_STYLES, POST_IMAGE_PROMPTS, STORY_VIDEO_PROMPTS, CAROUSEL_STRUCTURE, TEXT_OVERLAY_RULES
- Sub-agents (image/video) now explicitly generate AI generation directives in their enhancements
- Improved MD/TXT file upload with comprehensive keyword matching for section distribution
- Brand profile extraction from markdown content (name, industry, description, audience, website)

**App Streamlining - Simplified Navigation**:
- Consolidated from 5 tabs to 3 clean tabs:
  1. **Brand** → Setup + Analyze combined (enter info, upload assets, run analysis)
  2. **Guidelines** → View/edit/export brand guidelines
  3. **Chat** → Evolve and refine your brand with AI conversation
- **Prominent Upload**: Load brand projects right at the top of Brand tab
- **Simplified Sidebar**: Removed verbose agent display, cleaner account section
- **Removed Teams Tab**: Team collaboration feature removed for simplicity

**Key Features**:
- **Brand Profile System**: Store brand name, industry, description, target audience, website
- **Image Upload & Analysis**: Upload logos and materials for AI analysis
- **Auto-Generated Guidelines**: Analysis automatically creates initial brand guidelines
- **Brand Evolution Chat**: Dedicated chat for refining brand with AI
- **Guidelines Export**: Export as Markdown, Text, or Gemini Gem format
- **Database Persistence**: Save guidelines to PostgreSQL

**Earlier Dec 19, 2025 Updates**:
- **Gemini Gem Export**: New export format creates AI persona instructions for Google Gemini
  - Export brand guidelines as a "Brand Guardian" Gem
  - Paste into Gemini to create a custom AI that knows your brand
  - Includes brand identity, behavior rules, and example interactions
- **Load/Save Brand Projects**: Upload previously worked-on brands or save current work
  - Load: Upload JSON file to restore brand profile, guidelines, analysis, and colors
  - Save: Download complete brand project as JSON for later use
  - Supports both new 20-section format and legacy 6-section format with fallbacks
- **Professional 20-Section Guidelines**: Export now includes all 20 sections organized by category
  - Section 01: The Identity (Wordmark, Submark, Clearspace, Placement, Media Icons, Incorrect Usage)
  - Section 02: Color (Overview, Primary Palette, Secondary Palette, Usage & Pairings)
  - Section 03: Typography (Primary, Secondary, Style & Alignment)
  - Section 04: Visual Elements (Photography, Iconography, Motion)
  - Section 05: Applications (Digital, Social Media, Print, Voice & Messaging)
- **Improved Export**: Markdown and Text exports now include all 20 sections with proper headers
- **Brand Web Search**: Search for brands by name in addition to direct URL scraping
  - Enter brand names (e.g., "Apple", "Nike") and automatically find and scrape top results
  - Uses googlesearch-python to find brand websites
  - Configurable number of results per brand (1-10)
  - Toggle between "Search Brand Names" and "Enter URLs" methods
- **Dark Theme UI Improvements**: Removed white boxes, all form inputs now use consistent dark styling

**Dec 15, 2025 Updates**:
- **AI Provider Selection**: Choose between Gemini (Google) or Grok (xAI) for text/chat features
  - Gemini models: gemini-2.5-flash (default), gemini-2.5-pro, gemini-2.0-flash, gemini-2.0-flash-lite, gemini-1.5-pro, gemini-1.5-flash, gemini-1.5-flash-8b
  - Grok models: grok-3, grok-3-fast, grok-2, grok-2-mini
  - Model selection persists during session and applies to all AI features
  - Each model shows helpful description (Fast, Capable, etc.)
- **Creativity Slider for Evolve Tab**: Adjustable temperature control (0.0-2.0)
  - Modes: Conservative, Balanced, Creative, Bold, Experimental
  - Controls how adventurous AI suggestions are
- **Brand Inspiration Text Scraping & Sub-Agent Analysis**:
  - Scrapes not just images but also text/wording from inspiration websites
  - Extracts: headlines, taglines, key messaging, CTAs, and value propositions
  - Uses meta tags (og:title, og:description) as fallbacks for robust extraction
  - **Epistemic Signal Architect** sub-agent (Agent ID 8) analyzes brand messaging
  - Sub-agent analyzes linguistic patterns, tone, cognitive triggers, and brand personality
  - Sub-agent report is integrated into master brand analysis for comprehensive insights
  - UI displays scraped text in expandable section with re-analyze capability
- **Brand Inspiration Image Analysis with Sub-Agent**:
  - **Photocognition Systems Architect** sub-agent (Agent ID 9) analyzes scraped brand images
  - Analyzes visual identity systems, color palettes, typography, photography styles
  - Identifies brand personality through visual design choices
  - Sub-agent report integrated into master brand analysis for visual guidelines
  - UI displays image analysis in expandable section with re-analyze capability
  - Uses Gemini Vision or Grok Vision for actual image analysis
- **Brand Inspiration Video Analysis with Sub-Agent**:
  - Scrapes video URLs from inspiration websites (YouTube, Vimeo, Wistia, self-hosted)
  - **Aesthesis Epistemic Architect** sub-agent (Agent ID 10) analyzes brand video content
  - Analyzes video production styles, storytelling approaches, motion design patterns
  - Identifies video content strategy and platform-specific insights
  - Sub-agent report integrated into master brand analysis for video/multimedia guidelines
  - UI displays scraped videos and video analysis in expandable section with re-analyze capability
- **Output Template System**: Import custom templates for guideline exports with placeholders
- **Master Agent Sub-Agent Querying**:
  - Master agent can dynamically query sub-agents based on their roles
  - SUB_AGENT_REGISTRY defines available agents (text, image, video) with capabilities
  - query_sub_agent() dispatch function routes queries to appropriate sub-agent
  - Master agent uses [QUERY_SUBAGENT:role] syntax to request specialized expertise
  - Sub-agent responses integrated into master agent's chat output

**Dec 4, 2025 Updates**:
- **Brand Inspiration URL Scraping**: Added ability to scrape brand inspiration from website URLs
  - Enter URLs of brands you admire (e.g., apple.com, nike.com)
  - Automatically extracts images, colors, and brand elements
  - Displays scraped images and color palettes in Brand Setup tab
  - Inspiration data is integrated into brand analysis prompts
  - Uses BeautifulSoup with html.parser for robust HTML parsing
- **Improved Guidelines Generation**: Added retry logic (up to 3 attempts) for JSON parsing errors
- **Increased token limits**: Raised max_output_tokens to 8000 for more complete guidelines

**Dec 3, 2025 Updates**:
- Switched from Supabase to Replit's built-in PostgreSQL database for storage
- Simplified authentication to Replit Auth only
- Added users table to store user login information in PostgreSQL
- Added team collaboration feature: multiple users can work on one brand
- New Teams tab for creating teams, adding members, and sharing brand guidelines
- Increased image analysis limit from 3 to 15 images with slider control
- **AgentForge Integration via Shared Object Storage**:
  - Agent fetched from AgentForge's Object Storage bucket (added via "Add Bucket to Repl")
  - Uses default ObjectStorageClient() to access shared bucket
  - **Cognitive Brand Systems Architect** agent loaded from `public/agents/agent_7.json`
  - Fallback to HTTP API or default agent if unavailable
- AgentForge URL: https://agent-forge-CadillacMojo.replit.app
- AgentForge Bucket: replit-objstore-5b0599cc-f13a-477b-bf14-7b12657d2336

**Previous Changes (Nov 26, 2025)**:
- AI Model Switch: Gemini (chat/guidelines) + Grok (vision/image generation)
- Modern AgentForge-style dark theme UI
- Replit Auth Integration
- Auto-load custom agents from database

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
- **Brand Research**: Gemini AI for brand analysis.
- **Vision Analysis**: Gemini Vision for image/brand asset analysis.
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
- **Brand Research**: Gemini 2.5 Flash (AI-powered analysis)

### Technical Implementations
- **Brand Forge AI**:
    - **Brand Setup**: Collect brand profile (name, industry, description, target audience, website)
    - **Image Upload**: Store uploaded brand assets for analysis
    - **Brand Analysis**: 
      - Grok Vision for visual asset analysis (colors, typography, style)
      - Gemini for comprehensive brand profile generation
      - Auto-generates initial brand guidelines from analysis
    - **Guidelines Management**: View, edit, export, and regenerate guidelines
    - **Brand Evolution Chat**: 
      - Dedicated chat for brand morphing and refinement
      - Quick action buttons for common evolution requests
      - Apply evolution suggestions directly to guidelines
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
- **Google Gemini AI**: Chat, brand research, and guidelines generation (via Replit AI Integrations)
- **xAI Grok API**: Vision analysis and image generation (grok-2-vision-1212, grok-2-image-1212)
- **Replit Auth**: User authentication via HTTP headers
- **Supabase**: Data storage for guidelines and agents

### Python Libraries
- **streamlit**: Web application framework
- **google-genai**: Google Gemini AI client
- **requests**: HTTP client for API calls
- **openai**: OpenAI-compatible API client (for Grok image generation)
- **tenacity**: Retry logic
- **supabase**: Supabase client

### Configuration Requirements
- `AI_INTEGRATIONS_GEMINI_API_KEY`: Gemini API key (auto-configured via Replit AI Integrations)
- `AI_INTEGRATIONS_GEMINI_BASE_URL`: Gemini base URL (auto-configured via Replit AI Integrations)
- `XAI_API_KEY`: xAI API key for Grok image generation (required for image features)
- `DATABASE_URL`: Replit PostgreSQL database URL (auto-configured)
- `DEFAULT_AGENT_NAME`: Optional default agent name for auto-loading
