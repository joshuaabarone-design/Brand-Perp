# Creative Data Insights & GPT Agent Builder

## Overview

This repository contains three Streamlit-based applications:

1. **Market Branding Agent** (branding_agent.py): An interactive AI-powered branding consultant that provides marketing advice and generates brand visuals. Features include chat-based consultation and AI image generation for logos, color palettes, social media posts, and brand aesthetics.

2. **Creative Data Insights** (app.py): A data visualization and insights application that leverages OpenAI's API to provide AI-powered analytics. Designed for interactive data exploration with plotly visualizations and intelligent analysis capabilities.

3. **GPT Agent Builder** (gpt_agent_builder.py): An AI agent creation tool that reads Word documents from Supabase storage, analyzes them using GPT-5, creates custom AI agents based on document content, and generates dynamic input forms for user data collection. **NEW: Now automatically extracts and analyzes external sources (URLs) referenced in documents** to create more comprehensive agents. Agent configurations are stored back in Supabase.

Applications use GPT-4o and gpt-image-1 models for AI-powered features.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit for web UI
- **Visualization**: Plotly (both Express and Graph Objects) for interactive charts and dashboards
- **Layout**: Wide layout configuration for better data visualization space
- **Page Configuration**: Custom title "Creative Data Insights" with chart emoji branding

### Backend Architecture
- **Language**: Python
- **Data Processing**: Pandas and NumPy for data manipulation and analysis
- **API Integration**: OpenAI client for AI-powered insights
- **Error Handling**: Tenacity library for robust retry logic with exponential backoff
  - Rationale: AI API calls can fail due to rate limits; automatic retry with backoff ensures reliability
  - Retry strategy: Up to 7 attempts with exponential backoff (2-128 seconds)
  - Specific handling for rate limit errors (429 status codes)

### Design Patterns
- **Retry Pattern**: Decorator-based retry logic for API resilience
  - Problem: OpenAI API can return rate limit errors under heavy load
  - Solution: Exponential backoff retry mechanism that specifically detects rate limit errors
  - Alternatives: Simple retry without backoff (rejected - can overwhelm API), no retry (rejected - poor UX)
  - Pros: Automatic recovery, user-transparent, configurable
  - Cons: May increase latency in failure scenarios

- **Environment-based Configuration**: API credentials stored in environment variables for security
  - Problem: API keys should not be hardcoded
  - Solution: Environment variable injection (AI_INTEGRATIONS_OPENAI_API_KEY, AI_INTEGRATIONS_OPENAI_BASE_URL)
  - Pros: Secure, deployment-flexible
  - Cons: Requires proper environment setup

### AI Model Configuration
- **Fixed Model Version**: GPT-5 (released August 7, 2025) is hardcoded per explicit requirement
- **Rationale**: Consistency in AI responses and feature availability
- **Note**: Model version should only be changed upon explicit user request

## External Dependencies

### Third-Party Services
- **OpenAI API**: Primary AI service for generating insights and analysis
  - Custom base URL support for flexible deployment
  - Structured response format support (json mode capability indicated)

- **Supabase**: Backend-as-a-Service for GPT Agent Builder
  - Storage: Hosts Word documents in "BrandPerp Agent" bucket
  - Database: Stores agent configurations in "agents" table
  - Auto-connects using environment variables
  
### Python Libraries
- **streamlit**: Web application framework
- **pandas**: Data manipulation and analysis
- **numpy**: Numerical computing
- **plotly**: Interactive visualization (express and graph_objects modules)
- **openai**: Official OpenAI Python client
- **tenacity**: Retry/resilience library for API calls
- **supabase**: Supabase Python client for storage and database operations
- **python-docx**: Word document (.docx) processing and text extraction
- **requests**: HTTP library for fetching external sources
- **beautifulsoup4**: HTML parsing for web content extraction
- **lxml**: XML/HTML parser for BeautifulSoup

### Configuration Requirements
- `AI_INTEGRATIONS_OPENAI_API_KEY`: OpenAI API authentication key
- `AI_INTEGRATIONS_OPENAI_BASE_URL`: Custom OpenAI API endpoint (optional override)
- `SUPABASE_URL`: Supabase project URL for GPT Agent Builder
- `SUPABASE_KEY`: Supabase API key (anon/public key) for authentication

### Supabase Configuration (GPT Agent Builder)
- **Storage Bucket**: "BrandPerp Agent" - contains Word documents for agent creation
- **Database Table**: "agents" - stores agent configurations including system prompts and input schemas
- **Auto-connection**: App automatically uses environment credentials, no manual input required

## Market Branding Agent Features (November 2025)

The Market Branding Agent is a standalone interactive application that combines AI-powered branding consultation with image generation capabilities.

### Chat Consultation
- **AI Model**: GPT-4o for intelligent branding and marketing advice
- **Conversation Context**: Maintains full conversation history within the session
- **Built-in Expert**: Professional branding consultant persona with expertise in:
  - Brand positioning and messaging
  - Target audience analysis
  - Marketing strategy development
  - Visual identity guidance
  - Digital marketing and social media

### Image Generation (November 2025)
AI-powered visual asset creation for branding projects

**How it works:**
1. **Tabbed Interface**: Separate tabs for Chat, Image Generation, and Image Review
2. **Prompt Input**: Text area for describing desired images
3. **Example Prompts**: Quick-start buttons for common branding needs:
   - Logo Concept: Professional logo designs
   - Brand Colors: Color palette mood boards
   - Social Media Post: Engaging social media designs
   - Brand Aesthetic: Cohesive brand mood boards
4. **Size Options**: Multiple aspect ratios (1024x1024, 1792x1024, 1024x1792)
5. **Image Display**: Generated images display with captions and persist during the session

**Technical Implementation:**
- **Model**: gpt-image-1 (OpenAI's image generation model)
- **Format**: Base64-encoded PNG images
- **Quality**: High quality setting for professional results
- **Storage**: Session-based (images stored in Streamlit session state)
- **Display**: Data URIs for immediate rendering in browser

**Use Cases:**
- Generate logo concepts for new brands
- Create color palette visualizations
- Design social media post templates
- Develop brand aesthetic mood boards
- Visualize marketing campaign ideas

**User Experience:**
- Example prompts help users get started quickly
- Generated images persist across tab switches
- Clear error messages for failed generations
- Loading indicators during image creation (15-90 seconds typical)

### Brand Fluency Review (November 2025)
**NEW Feature**: AI-powered brand consistency analysis using GPT-4o vision

**How it works:**
1. **Brand Guidelines**: Define brand standards across six categories:
   - Brand Colors: Color palette specifications
   - Typography: Font families and usage rules
   - Tone & Voice: Communication style guidelines
   - Visual Style: Design aesthetic and principles
   - Logo Usage: Logo placement and usage rules
   - Other Guidelines: Additional brand requirements
2. **Image Upload**: Upload existing brand materials (logos, social posts, ads, graphics)
3. **AI Analysis**: GPT-4o vision analyzes uploaded images against brand guidelines
4. **Detailed Feedback**: Receive comprehensive brand fluency report including:
   - Overall Brand Fluency Score (0-100)
   - Strengths: What aligns well with brand standards
   - Areas for Improvement: Elements that need adjustment
   - Specific Recommendations: Actionable suggestions
   - Visual Analysis: Detailed description of visual elements

**Technical Implementation:**
- **Model**: GPT-4o with vision capabilities for image analysis
- **Input**: Base64-encoded images (png, jpg, jpeg, webp formats supported)
- **Guidelines Storage**: Session state persistence for brand standards
- **Review History**: All analyses persist during session for comparison
- **Error Handling**: Graceful handling of API failures and invalid uploads

**Use Cases:**
- Validate new marketing materials against brand standards
- Ensure brand consistency across different assets
- Train team members on brand guidelines
- Quality control for external agencies or freelancers
- Document brand adherence for stakeholders

**User Experience:**
- Optional brand guidelines (can analyze without guidelines for general quality feedback)
- Save/reuse brand standards across multiple reviews
- Side-by-side display of image and analysis
- Expandable review history for reference
- Clear loading indicators during analysis (5-15 seconds typical)

## GPT Agent Builder Features

### External Source Analysis (November 2025)
The agent builder can optionally discover and analyze external sources referenced in Word documents:

**How it works:**
1. **URL Extraction**: Scans documents for both hyperlinks and plain-text URLs using python-docx relationships API and regex patterns
2. **Content Fetching**: Downloads content from each URL with multiple security measures
3. **Content Processing**: Extracts main text from HTML pages using BeautifulSoup, removing navigation/scripts/styles
4. **Integrated Analysis**: GPT-5 analyzes both the document AND external sources together to create comprehensive agents
5. **User Control**: Checkbox to enable/disable external source fetching (**disabled by default** for security)

**Security Implementation:**
- **IPv4 and IPv6 Validation**: Resolves all DNS records and validates each IP address
- **Private Network Blocking**: Blocks private (10.x, 192.168.x, 172.x), loopback (127.x), and link-local (169.254.x, fe80::) addresses
- **HTTP DNS Rebinding Protection**: Uses IP pinning for HTTP requests to prevent DNS rebinding attacks
- **HTTPS TLS Verification**: Always validates TLS certificates for HTTPS connections (hostname-based)
- **Manual Redirect Handling**: Validates each redirect hop independently (max 5 redirects)
- **Protocol Restrictions**: Only HTTP/HTTPS protocols allowed
- **Resource Limits**: 15-second timeout, 5MB maximum content size per source
- **Status Code Validation**: Only accepts 2xx HTTP responses

**Security Limitations:**
⚠️ **Important**: While comprehensive security measures are in place, advanced DNS rebinding attacks against HTTPS endpoints may still be theoretically possible due to Time-of-Check-Time-of-Use (TOCTOU) gaps in DNS resolution. The feature is disabled by default and displays security warnings. Only enable for documents from fully trusted sources.

**Security Trade-offs:**
- HTTP requests use IP pinning (full DNS rebinding protection)
- HTTPS requests use hostnames to preserve TLS certificate validation (accepts theoretical DNS rebinding risk)
- Rationale: TLS integrity is prioritized over complete DNS rebinding mitigation for HTTPS

**UI Indicators:**
- **Disabled by default** with explicit security warning
- Progress bar during fetching
- Success/failure counts for each source
- Expandable views of analyzed vs failed sources
- Source titles, URLs, and content lengths displayed
- Integration status shown in Analysis & Agent tab

**Benefits:**
- Agents gain knowledge from referenced materials (research papers, websites, documentation)
- More context-aware and comprehensive agent responses
- Automatic citation tracking
- No manual copy-pasting of external content needed