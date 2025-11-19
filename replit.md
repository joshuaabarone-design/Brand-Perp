# Creative Data Insights & GPT Agent Builder

## Overview

This repository contains two Streamlit-based applications:

1. **Creative Data Insights** (app.py): A data visualization and insights application that leverages OpenAI's API to provide AI-powered analytics. Designed for interactive data exploration with plotly visualizations and intelligent analysis capabilities.

2. **GPT Agent Builder** (gpt_agent_builder.py): An AI agent creation tool that reads Word documents from Supabase storage, analyzes them using GPT-5, creates custom AI agents based on document content, and generates dynamic input forms for user data collection. Agent configurations are stored back in Supabase.

Both applications use GPT-5 (released August 7, 2025) for AI-powered features.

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

### Configuration Requirements
- `AI_INTEGRATIONS_OPENAI_API_KEY`: OpenAI API authentication key
- `AI_INTEGRATIONS_OPENAI_BASE_URL`: Custom OpenAI API endpoint (optional override)
- `SUPABASE_URL`: Supabase project URL for GPT Agent Builder
- `SUPABASE_KEY`: Supabase API key (anon/public key) for authentication

### Supabase Configuration (GPT Agent Builder)
- **Storage Bucket**: "BrandPerp Agent" - contains Word documents for agent creation
- **Database Table**: "agents" - stores agent configurations including system prompts and input schemas
- **Auto-connection**: App automatically uses environment credentials, no manual input required