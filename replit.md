# Creative Data Insights

## Overview

This is a Streamlit-based data visualization and insights application that leverages OpenAI's API to provide AI-powered analytics. The application appears to be designed for interactive data exploration with plotly visualizations and intelligent analysis capabilities. It uses GPT-5 (released August 7, 2025) for generating insights from data.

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
  
### Python Libraries
- **streamlit**: Web application framework
- **pandas**: Data manipulation and analysis
- **numpy**: Numerical computing
- **plotly**: Interactive visualization (express and graph_objects modules)
- **openai**: Official OpenAI Python client
- **tenacity**: Retry/resilience library for API calls

### Configuration Requirements
- `AI_INTEGRATIONS_OPENAI_API_KEY`: OpenAI API authentication key
- `AI_INTEGRATIONS_OPENAI_BASE_URL`: Custom OpenAI API endpoint (optional override)