# Brand Forge AI

## Overview
Brand Forge AI is an AI-powered branding and marketing consultation platform. It offers AI-driven branding consultation, brand research, visual asset generation (logos, color palettes, mood boards), brand consistency analysis, and comprehensive brand guideline creation. The platform leverages Gemini AI for chat consultation, brand research, and guideline generation, Grok Vision for brand analysis, and Grok Aurora for visual asset generation. It integrates persistent storage of brand guidelines via PostgreSQL with Replit Auth for authentication. The project aims to provide professional AI tools to help businesses enhance their branding with expert guidance and visual assets.

## User Preferences
Preferred communication style: Simple, everyday language.
UI preference: Modern AgentForge-style design with dark theme.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit for all web user interfaces.
- **Styling**: Custom CSS with AgentForge-style dark theme (indigo/purple accents).
- **UI/UX**: Card-based layouts, gradient backgrounds, modern typography, and a consolidated 3-tab navigation system (`Brand`, `Guidelines`, `Chat`).

### Backend Architecture
- **Language**: Python.
- **AI Integration**:
  - Gemini client (`google-genai`) for chat, vision, and guidelines generation.
  - Grok/xAI client for image generation and vision analysis.
- **Data Processing**: Pandas and NumPy for data manipulation.
- **Resilience**: Tenacity library for retry logic with exponential backoff for API calls.

### Design Patterns
- **Retry Pattern**: Decorator-based retry mechanism for API calls.
- **Environment-based Configuration**: API keys managed via environment variables.
- **Multi-Tenant Security**: Two-layer authentication (Replit Auth for UI, user_id filtering for database).

### AI Model Configuration
- **Chat/Guidelines**: Gemini 2.5 Flash (user-selectable models available).
- **Vision Analysis**: Grok Vision (grok-2-vision-1212) or Gemini Vision.
- **Image Generation**: Grok Aurora (grok-2-image-1212).
- **Brand Research**: Gemini 2.5 Flash.

### Technical Implementations
- **Brand Profile System**: Stores brand name, industry, description, target audience, and website.
- **Image/Text/Video Upload & Analysis**: AI-powered analysis of uploaded assets and scraped content from inspiration URLs. Sub-agents (Epistemic Signal Architect, Photocognition Systems Architect, Aesthesis Epistemic Architect) specialize in text, image, and video analysis respectively.
- **Auto-Generated Guidelines**: Initial brand guidelines generated from AI analysis, supporting a professional 20-section structure.
- **Brand Evolution Chat**: Dedicated chat for refining brand with AI, allowing direct application of suggestions to guidelines.
- **Guidelines Export**: Export as Markdown, Text, or Gemini Gem format.
- **Output Template System**: Allows importing custom templates for guideline exports.
- **Chunked Sub-Agent Enhancement System**: Processes guidelines enhancement one section at a time with database persistence, allowing resumption of work.
- **Master Agent Sub-Agent Querying**: Master agent can dynamically query specialized sub-agents.
- **Load/Save Brand Projects**: Functionality to upload and download brand project data as JSON.

### System Design Choices
- **Modularity**: Distinct tabs for different features.
- **Scalability**: Relies on external AI services and cloud databases.
- **Modern UI**: AgentForge-style dark theme with interactive elements.

## External Dependencies

### Third-Party Services
- **Google Gemini AI**: Chat, brand research, and guidelines generation (via Replit AI Integrations).
- **xAI Grok API**: Vision analysis and image generation.
- **Replit Auth**: User authentication.
- **PostgreSQL**: Data storage for brand guidelines and user information.

### Python Libraries
- **streamlit**: Web application framework.
- **google-genai**: Google Gemini AI client.
- **requests**: HTTP client for API calls.
- **openai**: OpenAI-compatible API client (used for Grok image generation).
- **tenacity**: Retry logic.
- **psycopg2-binary**: PostgreSQL adapter.
- **BeautifulSoup**: HTML parsing for web scraping.
- **googlesearch-python**: For brand web search.

### Configuration Requirements
- `AI_INTEGRATIONS_GEMINI_API_KEY`: Gemini API key (auto-configured via Replit AI Integrations).
- `AI_INTEGRATIONS_GEMINI_BASE_URL`: Gemini base URL (auto-configured via Replit AI Integrations).
- `XAI_API_KEY`: xAI API key for Grok functionality.
- `DATABASE_URL`: Replit PostgreSQL database URL (auto-configured).