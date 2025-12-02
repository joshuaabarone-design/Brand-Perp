import streamlit as st
import streamlit.components.v1 as components
import os
import base64
import json
import requests
from datetime import datetime
from openai import OpenAI
from supabase import create_client, Client
from typing import Dict, List, Optional, Any
from google import genai
from google.genai import types

# Modern AgentForge-style CSS
AGENTFORGE_STYLE = """
<style>
    /* Dark theme with indigo/purple accents */
    :root {
        --primary: #6366f1;
        --primary-hover: #818cf8;
        --secondary: #8b5cf6;
        --accent: #a855f7;
        --success: #10b981;
        --warning: #f59e0b;
        --danger: #ef4444;
        --bg-primary: #0f172a;
        --bg-secondary: #1e293b;
        --bg-card: #1e293b;
        --bg-card-hover: #334155;
        --text-primary: #f1f5f9;
        --text-secondary: #94a3b8;
        --border: #334155;
    }
    
    /* Main container styling */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%);
    }
    
    /* Header styling */
    .main-header {
        background: linear-gradient(90deg, #6366f1 0%, #8b5cf6 50%, #a855f7 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    
    .sub-header {
        color: #94a3b8;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    
    /* Card styling */
    .agent-card {
        background: linear-gradient(145deg, #1e293b 0%, #0f172a 100%);
        border: 1px solid #334155;
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.3);
    }
    
    .agent-card:hover {
        border-color: #6366f1;
        box-shadow: 0 0 20px rgba(99, 102, 241, 0.2);
        transform: translateY(-2px);
    }
    
    .feature-card {
        background: rgba(30, 41, 59, 0.8);
        backdrop-filter: blur(10px);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 1.25rem;
        margin: 0.5rem 0;
        transition: all 0.2s ease;
    }
    
    .feature-card:hover {
        border-color: #6366f1;
        background: rgba(30, 41, 59, 0.95);
    }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #1e1b4b 100%);
        border-right: 1px solid #334155;
    }
    
    section[data-testid="stSidebar"] .stMarkdown {
        color: #e2e8f0;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        transition: all 0.2s ease;
        box-shadow: 0 4px 14px 0 rgba(99, 102, 241, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(99, 102, 241, 0.4);
    }
    
    .stButton > button[kind="secondary"] {
        background: transparent;
        border: 1px solid #6366f1;
        color: #6366f1;
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(15, 23, 42, 0.8);
        padding: 8px;
        border-radius: 12px;
        border: 1px solid #334155;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 8px;
        color: #94a3b8;
        padding: 0.75rem 1.25rem;
        font-weight: 500;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        color: white;
    }
    
    /* Input styling */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div > div {
        background: #1e293b;
        border: 1px solid #334155;
        border-radius: 8px;
        color: #f1f5f9;
    }
    
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #6366f1;
        box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.2);
    }
    
    /* Chat message styling */
    .stChatMessage {
        background: rgba(30, 41, 59, 0.6);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 1rem;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background: rgba(30, 41, 59, 0.8);
        border: 1px solid #334155;
        border-radius: 8px;
        color: #f1f5f9;
    }
    
    /* Success/Info/Warning styling */
    .stSuccess {
        background: rgba(16, 185, 129, 0.1);
        border: 1px solid #10b981;
        border-radius: 8px;
    }
    
    .stInfo {
        background: rgba(99, 102, 241, 0.1);
        border: 1px solid #6366f1;
        border-radius: 8px;
    }
    
    .stWarning {
        background: rgba(245, 158, 11, 0.1);
        border: 1px solid #f59e0b;
        border-radius: 8px;
    }
    
    /* Metric styling */
    .metric-card {
        background: linear-gradient(145deg, #1e293b 0%, #0f172a 100%);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 1.25rem;
        text-align: center;
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        background: linear-gradient(90deg, #6366f1 0%, #a855f7 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .metric-label {
        color: #94a3b8;
        font-size: 0.875rem;
        margin-top: 0.5rem;
    }
    
    /* Divider styling */
    hr {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, #334155, transparent);
        margin: 1.5rem 0;
    }
    
    /* Research card styling */
    .research-result {
        background: linear-gradient(145deg, rgba(99, 102, 241, 0.1) 0%, rgba(139, 92, 246, 0.05) 100%);
        border: 1px solid #6366f1;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    
    .source-badge {
        display: inline-block;
        background: rgba(99, 102, 241, 0.2);
        color: #a5b4fc;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.75rem;
        margin: 0.25rem;
    }
    
    /* Agent status indicator */
    .agent-status {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        padding: 0.5rem 1rem;
        background: rgba(16, 185, 129, 0.1);
        border: 1px solid #10b981;
        border-radius: 20px;
        color: #10b981;
        font-size: 0.875rem;
    }
    
    .status-dot {
        width: 8px;
        height: 8px;
        background: #10b981;
        border-radius: 50%;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }
    
    /* Global text colors for visibility */
    .stApp, .stApp p, .stApp span, .stApp div, .stApp label {
        color: #f1f5f9;
    }
    
    .stMarkdown, .stMarkdown p, .stMarkdown span, .stMarkdown li {
        color: #f1f5f9;
    }
    
    .stChatMessage p, .stChatMessage span, .stChatMessage li {
        color: #f1f5f9;
    }
    
    /* Labels and captions */
    .stTextInput label, .stTextArea label, .stSelectbox label, .stFileUploader label {
        color: #e2e8f0 !important;
    }
    
    .stCaption, [data-testid="stCaptionContainer"] {
        color: #94a3b8 !important;
    }
    
    /* Expander content */
    .streamlit-expanderContent, .streamlit-expanderContent p {
        color: #f1f5f9;
    }
    
    /* Form elements */
    .stForm label, .stRadio label, .stCheckbox label {
        color: #e2e8f0 !important;
    }
    
    /* Headers */
    h1, h2, h3, h4, h5, h6 {
        color: #f1f5f9 !important;
    }
    
    /* Links */
    a {
        color: #818cf8;
    }
    
    a:hover {
        color: #a5b4fc;
    }
    
    /* Lists */
    ul, ol, li {
        color: #f1f5f9;
    }
    
    /* Strong and emphasis */
    strong, b {
        color: #f1f5f9;
    }
    
    em, i {
        color: #e2e8f0;
    }
    
    /* Code blocks */
    code {
        color: #a5b4fc;
        background: rgba(99, 102, 241, 0.1);
    }
    
    /* Hide default Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #0f172a;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #334155;
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #475569;
    }
</style>
"""

# Replit Auth helper functions
def get_replit_user() -> Optional[Dict[str, str]]:
    """Get the current Replit authenticated user from headers"""
    try:
        headers = st.context.headers
        if headers:
            user_id = headers.get('X-Replit-User-Id')
            user_name = headers.get('X-Replit-User-Name')
            user_roles = headers.get('X-Replit-User-Roles', '')
            
            if user_id and user_name:
                return {
                    'id': user_id,
                    'name': user_name,
                    'roles': user_roles,
                    'profile_image': headers.get('X-Replit-User-Profile-Image', ''),
                    'url': headers.get('X-Replit-User-Url', '')
                }
    except Exception as e:
        pass
    
    return None

def render_replit_auth_button():
    """Render the Replit Auth login button for unauthenticated users"""
    auth_html = """
    <div style="display: flex; justify-content: center; padding: 10px;">
        <script 
            authed="location.reload()" 
            src="https://auth.util.repl.co/script.js">
        </script>
    </div>
    """
    components.html(auth_html, height=60)

st.set_page_config(
    page_title="Brand Forge AI",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject custom CSS
st.markdown(AGENTFORGE_STYLE, unsafe_allow_html=True)

@st.cache_resource
def init_grok():
    """Initialize Grok/xAI client for image generation using Aurora model"""
    api_key = os.environ.get("XAI_API_KEY")
    
    if not api_key:
        return None
    
    return OpenAI(api_key=api_key, base_url="https://api.x.ai/v1")

@st.cache_resource
def init_gemini():
    """Initialize Gemini client for chat and vision - using Replit AI Integrations"""
    api_key = os.environ.get("AI_INTEGRATIONS_GEMINI_API_KEY")
    base_url = os.environ.get("AI_INTEGRATIONS_GEMINI_BASE_URL")
    
    if not api_key or not base_url:
        st.error("Gemini AI not configured")
        return None
    
    return genai.Client(
        api_key=api_key,
        http_options={
            'api_version': '',
            'base_url': base_url
        }
    )

@st.cache_resource
def init_supabase():
    """Initialize Supabase client"""
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_KEY")
    
    if not url or not key:
        return None
    
    return create_client(url, key)

def search_brand_with_gemini(client, query: str, search_type: str = "general") -> Optional[Dict[str, Any]]:
    """Research brand information using Gemini AI"""
    if not client:
        return None
    
    search_prompts = {
        "general": f"""You are a brand research analyst. Analyze the brand/company "{query}" and provide comprehensive information about:

1. **Company Overview**: History, founding, and evolution
2. **Brand Positioning**: Value proposition and market position
3. **Target Audience**: Demographics and market segment
4. **Products/Services**: Key offerings
5. **Brand Personality**: Voice, values, and character
6. **Visual Identity**: Logo style, colors, design aesthetic
7. **Social Media Presence**: Platforms and engagement style
8. **Competitive Position**: Key differentiators
9. **Customer Perception**: General reputation and reviews
10. **Notable Campaigns**: Memorable marketing efforts

Provide detailed, well-structured information based on your knowledge.""",
        
        "social": f"""You are a social media brand analyst. Analyze the social media presence and branding of "{query}":

1. **Primary Platforms**: Which social networks they use
2. **Content Style**: Themes and content types
3. **Engagement Strategies**: How they interact with followers
4. **Brand Voice**: Tone and personality on social
5. **Visual Content**: Style of images and videos
6. **Hashtag Strategy**: Common hashtags used
7. **Community Approach**: How they build community
8. **Influencer Work**: Collaborations and partnerships
9. **User Content**: UGC strategies
10. **Notable Campaigns**: Viral or successful campaigns

Focus on observable social media branding elements.""",
        
        "visual": f"""You are a visual brand analyst. Describe the visual branding and identity of "{query}":

1. **Logo Design**: Description, variations, and evolution
2. **Brand Colors**: Primary and secondary colors (include hex codes if known)
3. **Typography**: Font choices and type hierarchy
4. **Design Style**: Overall aesthetic (minimalist, bold, playful, etc.)
5. **Photography Style**: Image treatment and subject matter
6. **Iconography**: Graphic elements and icons used
7. **Packaging**: Package design if applicable
8. **Website Design**: Digital presence aesthetic
9. **Marketing Materials**: Design patterns in ads and collateral
10. **Brand Guidelines**: Observable style rules

Provide specific, visual details about the brand's identity."""
    }
    
    prompt = search_prompts.get(search_type, search_prompts["general"])
    
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config={
                "temperature": 0.3,
                "max_output_tokens": 2000
            }
        )
        
        content = response.text if response.text else ""
        
        return {
            "content": content,
            "citations": [],
            "model": "gemini-2.5-flash",
            "search_type": search_type
        }
    except Exception as e:
        print(f"Gemini research error: {str(e)}")
        return None

def generate_guidelines_export(guidelines: Dict[str, str], format_type: str = "markdown") -> str:
    """Generate exportable brand guidelines content"""
    timestamp = datetime.now().strftime("%Y-%m-%d")
    
    if format_type == "markdown":
        content = f"""# Brand Guidelines
Generated by Brand Forge AI on {timestamp}

---

## Brand Colors
{guidelines.get('Brand Colors', 'Not specified')}

---

## Typography
{guidelines.get('Typography', 'Not specified')}

---

## Tone & Voice
{guidelines.get('Tone & Voice', 'Not specified')}

---

## Visual Style
{guidelines.get('Visual Style', 'Not specified')}

---

## Logo Usage
{guidelines.get('Logo Usage', 'Not specified')}

---

## Other Guidelines
{guidelines.get('Other Guidelines', 'Not specified')}

---

*Generated with Brand Forge AI - Your AI Branding Partner*
"""
    else:
        content = f"""BRAND GUIDELINES
Generated by Brand Forge AI on {timestamp}

=====================================

BRAND COLORS
{guidelines.get('Brand Colors', 'Not specified')}

=====================================

TYPOGRAPHY
{guidelines.get('Typography', 'Not specified')}

=====================================

TONE & VOICE
{guidelines.get('Tone & Voice', 'Not specified')}

=====================================

VISUAL STYLE
{guidelines.get('Visual Style', 'Not specified')}

=====================================

LOGO USAGE
{guidelines.get('Logo Usage', 'Not specified')}

=====================================

OTHER GUIDELINES
{guidelines.get('Other Guidelines', 'Not specified')}

=====================================

Generated with Brand Forge AI - Your AI Branding Partner
"""
    
    return content

def render_dynamic_form(input_schema: List[Dict]) -> Dict:
    """Render dynamic input form based on schema"""
    user_inputs = {}
    
    st.markdown("### Your Information")
    st.markdown('<p style="color: #94a3b8;">Provide details to help the agent assist you better</p>', unsafe_allow_html=True)
    
    for field in input_schema:
        field_name = field.get('field_name', field.get('label', ''))
        label = field.get('label', field_name)
        field_type = field.get('type', 'text')
        required = field.get('required', False)
        description = field.get('description', '')
        options = field.get('options', [])
        
        label_text = f"{label} {'*' if required else ''}"
        
        if description:
            st.caption(description)
        
        if field_type == 'text':
            user_inputs[field_name] = st.text_input(label_text, key=f"input_{field_name}")
        elif field_type == 'textarea':
            user_inputs[field_name] = st.text_area(label_text, key=f"input_{field_name}")
        elif field_type == 'number':
            user_inputs[field_name] = st.number_input(label_text, key=f"input_{field_name}")
        elif field_type == 'select':
            user_inputs[field_name] = st.selectbox(label_text, options, key=f"input_{field_name}")
        elif field_type == 'date':
            user_inputs[field_name] = st.date_input(label_text, key=f"input_{field_name}")
        elif field_type == 'checkbox':
            user_inputs[field_name] = st.checkbox(label_text, key=f"input_{field_name}")
    
    return user_inputs

def chat_with_agent(gemini_client, system_prompt: str, messages: List[Dict[str, str]]) -> str:
    """Send message to agent and get response using Gemini AI"""
    from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception
    
    def is_rate_limit_error(exception: BaseException) -> bool:
        error_msg = str(exception)
        return ("429" in error_msg or "RATELIMIT_EXCEEDED" in error_msg or 
                "quota" in error_msg.lower() or "rate limit" in error_msg.lower())
    
    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=2, max=30),
        retry=retry_if_exception(is_rate_limit_error),
        reraise=True
    )
    def _make_request():
        combined_prompt = ""
        if system_prompt and system_prompt.strip():
            combined_prompt = f"System Instructions: {system_prompt}\n\n"
        
        conversation = ""
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if role == "user":
                conversation += f"User: {content}\n"
            elif role == "assistant":
                conversation += f"Assistant: {content}\n"
            elif role == "system":
                combined_prompt += f"Context: {content}\n"
        
        full_prompt = combined_prompt + conversation + "Assistant:"
        
        response = gemini_client.models.generate_content(
            model="gemini-2.5-flash",
            contents=full_prompt,
            config=types.GenerateContentConfig(
                max_output_tokens=2000
            )
        )
        
        if not response.text:
            return "I apologize, but I couldn't generate a response. Please try again."
        return response.text
    
    try:
        return _make_request()
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error in chat_with_agent: {error_details}")
        return f"I encountered an error: {str(e)}. Please try again or contact support if this persists."

def generate_brand_image(client, prompt: str, size: str = "1024x1024") -> Optional[str]:
    """Generate a branding image using Gemini (gemini-2.5-flash-image)"""
    from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(Exception)
    )
    def _make_request():
        response = client.models.generate_content(
            model="gemini-2.5-flash-image",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_modalities=["TEXT", "IMAGE"]
            )
        )
        
        if not response.candidates:
            return None
        
        candidate = response.candidates[0]
        if not candidate.content or not candidate.content.parts:
            return None
        
        for part in candidate.content.parts:
            if hasattr(part, 'inline_data') and part.inline_data:
                mime_type = part.inline_data.mime_type or "image/png"
                image_data = part.inline_data.data
                if isinstance(image_data, bytes):
                    image_data_str = base64.b64encode(image_data).decode('utf-8')
                else:
                    image_data_str = str(image_data)
                return f"data:{mime_type};base64,{image_data_str}"
        
        return None
    
    try:
        return _make_request()
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error in generate_brand_image: {error_details}")
        st.error(f"Image generation failed: {str(e)}")
        return None

def analyze_image_with_guidelines(grok_client: OpenAI, image_base64: str, guidelines: Dict[str, str]) -> str:
    """Analyze an image against brand guidelines using Grok Vision"""
    from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(Exception)
    )
    def _make_request():
        guidelines_text = "\n".join([f"**{key}**: {value}" for key, value in guidelines.items() if value])
        
        analysis_prompt = f"""You are a brand consistency expert. Analyze this image against the following brand guidelines and provide detailed feedback on brand fluency.

**Brand Guidelines:**
{guidelines_text if guidelines_text else "No specific guidelines provided - analyze general brand quality"}

**Please provide:**
1. **Overall Brand Fluency Score** (0-100): How well does this image align with the brand guidelines?
2. **Strengths**: What aspects work well with the brand?
3. **Areas for Improvement**: What could be adjusted to better match the guidelines?
4. **Specific Recommendations**: Actionable suggestions for improvement
5. **Visual Analysis**: Describe the key visual elements (colors, typography, composition, style)

Be specific and constructive in your feedback."""

        if image_base64.startswith('data:'):
            image_url = image_base64
        else:
            image_url = f"data:image/png;base64,{image_base64}"

        response = grok_client.chat.completions.create(
            model="grok-2-vision-1212",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": image_url,
                                "detail": "high"
                            }
                        },
                        {
                            "type": "text",
                            "text": analysis_prompt
                        }
                    ]
                }
            ],
            max_tokens=2000
        )
        
        if response.choices and len(response.choices) > 0:
            return response.choices[0].message.content
        return "I couldn't analyze the image. Please try again."
    
    try:
        return _make_request()
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error in analyze_image_with_guidelines: {error_details}")
        return f"Image analysis failed: {str(e)}"

def generate_brand_guidelines(gemini_client, brand_info: Dict[str, str]) -> Dict[str, str]:
    """Generate comprehensive brand guidelines using Gemini AI based on user input"""
    from pydantic import BaseModel
    
    class BrandGuidelines(BaseModel):
        Brand_Colors: str
        Typography: str
        Tone_Voice: str
        Visual_Style: str
        Logo_Usage: str
        Other_Guidelines: str
    
    try:
        custom_directions = brand_info.get('custom_directions', '')
        custom_directions_section = ""
        
        if custom_directions:
            custom_directions_section = f"""

**IMPORTANT - Custom User Directions:**
{custom_directions}

Please carefully follow these custom directions when creating the brand guidelines."""

        prompt = f"""You are an expert brand strategist. Based on the following information about a brand, create comprehensive brand guidelines across six key categories.

**Brand Information:**
- Brand Name: {brand_info.get('brand_name', 'N/A')}
- Industry: {brand_info.get('industry', 'N/A')}
- Target Audience: {brand_info.get('target_audience', 'N/A')}
- Brand Personality: {brand_info.get('brand_personality', 'N/A')}
- Additional Context: {brand_info.get('additional_context', 'N/A')}{custom_directions_section}

Please create detailed, specific brand guidelines for each of these six categories:

1. Brand_Colors: Specify a primary color palette with hex codes, secondary colors, and usage guidelines.
2. Typography: Recommend specific font families for headings and body text with usage guidelines.
3. Tone_Voice: Define the communication style, key adjectives, do's and don'ts for messaging.
4. Visual_Style: Describe the overall aesthetic, design principles, imagery style, and visual elements.
5. Logo_Usage: Provide guidelines for logo placement, minimum sizes, clear space, and what to avoid.
6. Other_Guidelines: Include any additional brand standards like photography style, iconography, etc.

Provide detailed content for each category."""

        response = gemini_client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=BrandGuidelines,
                max_output_tokens=4000
            )
        )
        
        if not response.text:
            return {}
        
        raw_guidelines = json.loads(response.text)
        guidelines = {
            'Brand Colors': raw_guidelines.get('Brand_Colors', ''),
            'Typography': raw_guidelines.get('Typography', ''),
            'Tone & Voice': raw_guidelines.get('Tone_Voice', ''),
            'Visual Style': raw_guidelines.get('Visual_Style', ''),
            'Logo Usage': raw_guidelines.get('Logo_Usage', ''),
            'Other Guidelines': raw_guidelines.get('Other_Guidelines', '')
        }
        return guidelines
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error in generate_brand_guidelines: {error_details}")
        st.error(f"Failed to generate guidelines: {str(e)}")
        return {}

def save_brand_guidelines(supabase: Client, name: str, guidelines: Dict[str, str], brand_info: Dict[str, str] = None) -> bool:
    """Save brand guidelines to Supabase with Replit Auth"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            st.error("You must be logged in to save guidelines. Please sign in with Replit.")
            return False
        
        user_id = current_user['id']
        
        data = {
            'user_id': user_id,
            'name': name,
            'guidelines': guidelines,
            'brand_info': brand_info
        }
        
        result = supabase.table('brand_guidelines').insert(data).execute()
        return True
    except Exception as e:
        error_str = str(e)
        if 'PGRST205' in error_str or 'not find the table' in error_str:
            st.error("Database table not found. Please run the SQL setup script.")
        else:
            st.error(f"Failed to save guidelines: {str(e)}")
        return False

def load_brand_guidelines(supabase: Client, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
    """Load saved brand guidelines from Supabase with pagination"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            return []
        
        user_id = current_user['id']
        
        result = supabase.table('brand_guidelines')\
            .select('id, name, guidelines, brand_info, created_at, updated_at')\
            .eq('user_id', user_id)\
            .order('created_at', desc=True)\
            .range(offset, offset + limit - 1)\
            .execute()
        
        guidelines_list = []
        if result.data:
            for item in result.data:
                guidelines_list.append({
                    'id': item.get('id'),
                    'name': item.get('name'),
                    'guidelines': item.get('guidelines', {}),
                    'brand_info': item.get('brand_info', {}),
                    'created_at': item.get('created_at'),
                    'updated_at': item.get('updated_at')
                })
        return guidelines_list
    except Exception as e:
        import traceback
        print(f"Error loading brand guidelines: {traceback.format_exc()}")
        return []

def search_brand_guidelines(supabase: Client, search_term: str, limit: int = 50) -> List[Dict[str, Any]]:
    """Search brand guidelines by name or content"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            return []
        
        user_id = current_user['id']
        
        result = supabase.table('brand_guidelines')\
            .select('id, name, guidelines, brand_info, created_at, updated_at')\
            .eq('user_id', user_id)\
            .ilike('name', f'%{search_term}%')\
            .order('created_at', desc=True)\
            .limit(limit)\
            .execute()
        
        guidelines_list = []
        if result.data:
            for item in result.data:
                guidelines_list.append({
                    'id': item.get('id'),
                    'name': item.get('name'),
                    'guidelines': item.get('guidelines', {}),
                    'brand_info': item.get('brand_info', {}),
                    'created_at': item.get('created_at'),
                    'updated_at': item.get('updated_at')
                })
        return guidelines_list
    except Exception as e:
        print(f"Error searching brand guidelines: {str(e)}")
        return []

def delete_brand_guidelines(supabase: Client, guideline_id: int) -> bool:
    """Delete a saved brand guideline"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            st.error("You must be logged in to delete guidelines.")
            return False
        
        user_id = current_user['id']
        supabase.table('brand_guidelines').delete().eq('id', guideline_id).eq('user_id', user_id).execute()
        return True
    except Exception as e:
        st.error(f"Failed to delete guidelines: {str(e)}")
        return False

def list_user_agents(supabase: Client) -> List[Dict[str, Any]]:
    """List all agents created by the current user"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            return []
        
        user_id = current_user['id']
        response = supabase.table('agents').select('id, name, document_name, created_at').eq('user_id', user_id).order('created_at', desc=True).execute()
        
        if response.data:
            return response.data
        return []
    except Exception as e:
        print(f"Error listing agents: {str(e)}")
        return []

def load_agent_from_db(supabase: Client, agent_id: int) -> Optional[Dict[str, Any]]:
    """Load a specific agent configuration from database"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            return None
        
        user_id = current_user['id']
        response = supabase.table('agents').select('*').eq('id', agent_id).eq('user_id', user_id).execute()
        
        if response.data and len(response.data) > 0:
            agent_data = response.data[0]
            return {
                'id': agent_data.get('id'),
                'name': agent_data.get('name', 'Custom Agent'),
                'document_name': agent_data.get('document_name', 'N/A'),
                'system_prompt': agent_data.get('system_prompt', ''),
                'input_schema': agent_data.get('input_schema', [])
            }
        return None
    except Exception as e:
        print(f"Error loading agent: {str(e)}")
        return None

def load_agent_by_name(supabase: Client, agent_name: str) -> Optional[Dict[str, Any]]:
    """Load a specific agent configuration by name from database"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            return None
        
        user_id = current_user['id']
        response = supabase.table('agents').select('*').eq('name', agent_name).eq('user_id', user_id).execute()
        
        if response.data and len(response.data) > 0:
            agent_data = response.data[0]
            return {
                'id': agent_data.get('id'),
                'name': agent_data.get('name', 'Custom Agent'),
                'document_name': agent_data.get('document_name', 'N/A'),
                'system_prompt': agent_data.get('system_prompt', ''),
                'input_schema': agent_data.get('input_schema', [])
            }
        return None
    except Exception as e:
        print(f"Error loading agent by name: {str(e)}")
        return None

def get_default_agent() -> Dict[str, Any]:
    """Get default branding agent configuration"""
    return {
        'id': None,
        'name': 'Brand Forge AI',
        'document_name': 'Built-in Brand Strategist',
        'system_prompt': '''You are Brand Forge AI, an elite brand strategist and marketing consultant with expertise in helping businesses develop and strengthen their brand identity. Your role is to provide strategic guidance on:

- Brand positioning and messaging architecture
- Target audience analysis and persona development
- Marketing strategy and campaign ideation
- Content strategy and brand storytelling
- Visual identity and brand guidelines
- Digital marketing and social media strategy
- Customer engagement and retention
- Competitive analysis and differentiation

You ask thoughtful questions to understand the client's business, industry, goals, and challenges. Then you provide actionable, specific recommendations tailored to their needs. You communicate in a professional yet approachable manner, making complex marketing concepts easy to understand.

When discussing visual branding, always consider colors, typography, imagery style, and overall aesthetic. Be specific with recommendations - suggest actual color palettes, font pairings, and design directions.''',
        'input_schema': []
    }

def render_sidebar(supabase, agent):
    """Render the modern sidebar"""
    with st.sidebar:
        # Logo and branding
        st.markdown("""
        <div style="text-align: center; padding: 1rem 0;">
            <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">🔮</div>
            <div style="font-size: 1.25rem; font-weight: 700; background: linear-gradient(90deg, #6366f1, #a855f7); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">Brand Forge AI</div>
            <div style="font-size: 0.75rem; color: #94a3b8;">AI-Powered Brand Strategy</div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Current Agent section
        st.markdown("### Current Agent")
        st.markdown(f"""
        <div class="agent-status">
            <div class="status-dot"></div>
            <span style="font-weight: 600;">{agent.get('name', 'Brand Forge AI')}</span>
        </div>
        """, unsafe_allow_html=True)
        
        st.caption(f"📄 {agent.get('document_name', 'Built-in')}")
        
        # Authentication section
        st.markdown("---")
        st.markdown("### Account")
        
        replit_user = get_replit_user()
        
        if replit_user:
            st.session_state.current_user = replit_user
            st.success(f"Signed in as {replit_user['name']}")
            
            if 'previous_user' not in st.session_state or st.session_state.previous_user != replit_user['id']:
                st.session_state.previous_user = replit_user['id']
                if 'agent_loaded' in st.session_state:
                    del st.session_state.agent_loaded
                if 'agent' in st.session_state:
                    del st.session_state.agent
                st.rerun()
        else:
            st.session_state.current_user = None
            st.markdown('<p style="color: #94a3b8; font-size: 0.875rem;">Sign in to save your work</p>', unsafe_allow_html=True)
            render_replit_auth_button()
        
        # Agent selection (if logged in)
        if supabase and st.session_state.get('current_user'):
            st.markdown("---")
            st.markdown("### Switch Agent")
            
            user_agents = list_user_agents(supabase)
            
            if user_agents:
                agent_options = ["Brand Forge AI (Default)"] + [
                    f"{a.get('name', 'Unnamed')}"
                    for a in user_agents
                ]
                
                selected = st.selectbox(
                    "Select agent",
                    agent_options,
                    key="agent_selector",
                    label_visibility="collapsed"
                )
                
                if st.button("Load Selected", use_container_width=True):
                    if selected == "Brand Forge AI (Default)":
                        st.session_state.agent = get_default_agent()
                        st.session_state.chat_history = []
                        st.rerun()
                    else:
                        idx = agent_options.index(selected) - 1
                        agent_data = user_agents[idx]
                        loaded = load_agent_from_db(supabase, agent_data['id'])
                        if loaded:
                            st.session_state.agent = loaded
                            st.session_state.chat_history = []
                            st.rerun()
        
        # Quick actions
        st.markdown("---")
        st.markdown("### Quick Actions")
        
        if st.button("🔄 New Conversation", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()
        
        # Features info
        st.markdown("---")
        st.markdown("""
        <div style="color: #94a3b8; font-size: 0.75rem;">
            <strong style="color: #e2e8f0;">Features:</strong><br>
            • AI Brand Consultation<br>
            • Brand Research<br>
            • Visual Asset Generation<br>
            • Brand Fluency Analysis<br>
            • Guidelines Builder
        </div>
        """, unsafe_allow_html=True)

def main():
    gemini_client = init_gemini()
    grok_client = init_grok()
    supabase = init_supabase()
    
    if not gemini_client:
        st.error("Gemini AI is required for this app. Please check the configuration.")
        st.stop()
    
    # Initialize session state
    if 'agent' not in st.session_state or 'agent_loaded' not in st.session_state:
        agent = None
        default_agent_name = os.environ.get('DEFAULT_AGENT_NAME', 'NeuroSemiotic Brand Architect')
        if supabase:
            agent = load_agent_by_name(supabase, default_agent_name)
        
        if not agent:
            agent = get_default_agent()
        
        st.session_state.agent = agent
        st.session_state.agent_loaded = True
    
    if 'user_context' not in st.session_state:
        st.session_state.user_context = {}
    
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    if 'brand_guidelines' not in st.session_state:
        st.session_state.brand_guidelines = {}
    
    if 'image_reviews' not in st.session_state:
        st.session_state.image_reviews = []
    
    if 'current_user' not in st.session_state:
        st.session_state.current_user = None
    
    if 'research_results' not in st.session_state:
        st.session_state.research_results = {}
    
    agent = st.session_state.agent
    
    # Render sidebar
    render_sidebar(supabase, agent)
    
    # Main header
    st.markdown('<h1 class="main-header">Brand Forge AI</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Your AI-powered brand strategy and visual identity platform</p>', unsafe_allow_html=True)
    
    # Input schema form if available
    input_schema = agent.get('input_schema', [])
    if input_schema:
        with st.expander("📋 Your Profile", expanded=False):
            user_inputs = render_dynamic_form(input_schema)
            if st.button("Save Information", type="primary"):
                st.session_state.user_context = user_inputs
                st.success("Information saved!")
    
    # Main tabs with modern styling
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "💬 Consult", 
        "🔍 Research", 
        "🎨 Create", 
        "📊 Analyze",
        "📋 Guidelines"
    ])
    
    # TAB 1: Chat Consultation
    with tab1:
        st.markdown("### Brand Consultation")
        st.markdown('<p style="color: #94a3b8;">Get expert advice on branding, marketing, and visual identity</p>', unsafe_allow_html=True)
        
        # Show research context indicator if active
        if st.session_state.get('research_results') and st.session_state.research_results.get('content'):
            research_query = st.session_state.get('research_query', 'Unknown brand')
            st.markdown(f"""
            <div class="status-badge" style="margin-bottom: 1rem;">
                <span class="status-dot"></span>
                Research Active: {research_query}
            </div>
            """, unsafe_allow_html=True)
            col1, col2 = st.columns([3, 1])
            with col2:
                if st.button("🗑️ Clear Research", key="clear_research_chat"):
                    st.session_state.research_results = {}
                    st.session_state.research_query = ""
                    st.rerun()
        
        # Chat container
        chat_container = st.container()
        
        with chat_container:
            for message in st.session_state.chat_history:
                with st.chat_message(message["role"]):
                    if message.get("image"):
                        st.image(message["image"], use_container_width=True)
                    st.markdown(message["content"])
        
        # Chat input
        if prompt := st.chat_input("Ask about branding, marketing, or request visuals..."):
            user_context = st.session_state.get('user_context', {})
            
            # Check for image generation request
            image_keywords = ['create', 'generate', 'make', 'design', 'show me', 'visualize',
                            'logo', 'image', 'graphic', 'visual', 'picture', 'illustration',
                            'color palette', 'mood board', 'social media post', 'brand aesthetic']
            
            prompt_lower = prompt.lower()
            is_image_request = any(k in prompt_lower for k in image_keywords)
            is_creation = any(w in prompt_lower for w in ['create', 'generate', 'make', 'design', 'show'])
            
            if is_image_request and is_creation:
                st.session_state.chat_history.append({"role": "user", "content": prompt})
                
                with st.chat_message("user"):
                    st.markdown(prompt)
                
                with st.chat_message("assistant"):
                    with st.spinner("Creating your visual..."):
                        image_data = generate_brand_image(grok_client, prompt, "1024x1024")
                        
                        if image_data:
                            st.markdown("Here's your generated image:")
                            st.image(image_data, use_container_width=True)
                            
                            if 'generated_images' not in st.session_state:
                                st.session_state.generated_images = []
                            st.session_state.generated_images.insert(0, {
                                'data': image_data,
                                'prompt': prompt,
                                'size': "1024x1024"
                            })
                            
                            response = f"I've created an image based on your request. You can also find it in the Create tab!"
                            st.markdown(response)
                            st.session_state.chat_history.append({"role": "assistant", "content": response, "image": image_data})
                        else:
                            response = "I encountered an issue creating the image. Please try the Create tab for more control."
                            st.markdown(response)
                            st.session_state.chat_history.append({"role": "assistant", "content": response})
            else:
                # Normal chat
                messages = []
                
                if user_context:
                    context_str = "User Information:\n" + "\n".join([f"- {k}: {v}" for k, v in user_context.items() if v])
                    messages.append({"role": "system", "content": context_str})
                
                # Add research context if available
                if st.session_state.get('research_results'):
                    research = st.session_state.research_results
                    research_context = f"\n\nBrand Research Context:\n{research.get('content', '')[:2000]}"
                    messages.append({"role": "system", "content": research_context})
                
                for msg in st.session_state.chat_history:
                    messages.append({"role": msg["role"], "content": msg["content"]})
                
                messages.append({"role": "user", "content": prompt})
                st.session_state.chat_history.append({"role": "user", "content": prompt})
                
                with st.chat_message("user"):
                    st.markdown(prompt)
                
                with st.chat_message("assistant"):
                    with st.spinner("Thinking..."):
                        response = chat_with_agent(
                            gemini_client,
                            agent.get('system_prompt', ''),
                            messages
                        )
                    st.markdown(response)
                
                st.session_state.chat_history.append({"role": "assistant", "content": response})
    
    # TAB 2: Brand Research
    with tab2:
        st.markdown("### Brand Research")
        st.markdown('<p style="color: #94a3b8;">Research brands and companies using AI-powered analysis</p>', unsafe_allow_html=True)
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            brand_query = st.text_input(
                "Enter brand or company name",
                placeholder="e.g., Nike, Apple, Tesla, or any company name",
                key="brand_research_query"
            )
        
        with col2:
            research_type = st.selectbox(
                "Research type",
                ["General Overview", "Social Media Focus", "Visual Identity"],
                key="research_type"
            )
        
        type_map = {
            "General Overview": "general",
            "Social Media Focus": "social",
            "Visual Identity": "visual"
        }
        
        if st.button("🔍 Research Brand", type="primary", use_container_width=True):
            if brand_query:
                with st.spinner(f"Researching {brand_query} with Gemini..."):
                    result = search_brand_with_gemini(gemini_client, brand_query, type_map[research_type])
                    
                    if result:
                        st.session_state.research_results = result
                        st.session_state.research_query = brand_query
                        st.success(f"Research complete for {brand_query}!")
                    else:
                        st.error("Failed to retrieve brand information. Please try again.")
            else:
                st.warning("Please enter a brand or company name to research.")
        
        # Display research results
        if st.session_state.get('research_results'):
            result = st.session_state.research_results
            query = st.session_state.get('research_query', 'Unknown')
            
            st.markdown(f"""
            <div class="research-result">
                <h3 style="color: #f1f5f9; margin: 0 0 1rem 0;">📊 Research Results: {query}</h3>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown(result.get('content', ''))
            
            # Sources
            citations = result.get('citations', [])
            if citations:
                st.markdown("---")
                st.markdown("**Sources:**")
                for idx, cite in enumerate(citations[:5]):
                    st.markdown(f'<span class="source-badge">{cite}</span>', unsafe_allow_html=True)
            
            # Action buttons
            col1, col2 = st.columns(2)
            with col1:
                if st.button("💬 Use in Consultation", use_container_width=True):
                    st.success("Research context added to your consultation! Go to the Consult tab to discuss.")
            with col2:
                if st.button("🗑️ Clear Research", use_container_width=True):
                    st.session_state.research_results = {}
                    st.rerun()
    
    # TAB 3: Image Generation
    with tab3:
        st.markdown("### Create Visual Assets")
        st.markdown('<p style="color: #94a3b8;">Generate logos, mood boards, and brand visuals with AI</p>', unsafe_allow_html=True)
        
        if 'current_image_prompt' not in st.session_state:
            st.session_state.current_image_prompt = ""
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            image_prompt = st.text_area(
                "Describe your visual",
                value=st.session_state.current_image_prompt,
                placeholder="e.g., A modern minimalist logo for a tech startup with blue and white colors",
                height=100,
                key="image_prompt"
            )
        
        with col2:
            st.markdown("**Size:**")
            image_size = st.selectbox(
                "Size",
                ["1024x1024", "1792x1024", "1024x1792"],
                index=0,
                label_visibility="collapsed"
            )
        
        # Quick prompts
        st.markdown("**Quick Templates:**")
        cols = st.columns(4)
        
        templates = [
            ("🎯 Logo", "A professional minimalist logo design for a tech company, clean and modern, using blue and silver colors"),
            ("🎨 Colors", "A sophisticated color palette mood board for a luxury brand with elegant color combinations"),
            ("📱 Social", "An engaging social media post design with modern typography and vibrant colors"),
            ("🖼️ Mood", "A cohesive brand mood board with textures, colors, and visual elements for a wellness brand")
        ]
        
        for idx, (label, template_prompt) in enumerate(templates):
            with cols[idx]:
                if st.button(label, use_container_width=True):
                    st.session_state.current_image_prompt = template_prompt
                    st.rerun()
        
        if st.button("✨ Generate Image", type="primary", use_container_width=True):
            if not image_prompt:
                st.warning("Please describe the image you want to create.")
            else:
                with st.spinner("Creating your visual with Gemini..."):
                    image_data = generate_brand_image(gemini_client, image_prompt, image_size)
                    
                    if image_data:
                        if 'generated_images' not in st.session_state:
                            st.session_state.generated_images = []
                        
                        st.session_state.generated_images.insert(0, {
                            'data': image_data,
                            'prompt': image_prompt,
                            'size': image_size
                        })
                        st.success("Image generated!")
                        st.rerun()
        
        # Generated images gallery
        if 'generated_images' in st.session_state and st.session_state.generated_images:
            st.markdown("---")
            st.markdown("### Generated Images")
            
            for idx, img_data in enumerate(st.session_state.generated_images):
                with st.container():
                    st.image(img_data['data'], caption=img_data['prompt'][:100] + "...", use_container_width=True)
                    st.caption(f"Size: {img_data['size']}")
                    
                    col1, col2 = st.columns([1, 1])
                    with col1:
                        try:
                            image_data_str = img_data['data']
                            if image_data_str.startswith('data:'):
                                image_bytes = base64.b64decode(image_data_str.split(',')[1])
                            else:
                                image_bytes = base64.b64decode(image_data_str)
                            
                            mime_type = "image/jpeg" if "jpeg" in img_data['data'] else "image/png"
                            file_ext = "jpg" if "jpeg" in img_data['data'] else "png"
                            st.download_button(
                                label="⬇️ Download Image",
                                data=image_bytes,
                                file_name=f"brand_image_{idx+1}.{file_ext}",
                                mime=mime_type,
                                use_container_width=True,
                                key=f"download_img_{idx}"
                            )
                        except Exception as e:
                            st.warning("Unable to prepare download")
                    with col2:
                        if st.button("🗑️ Remove", key=f"remove_img_{idx}", use_container_width=True):
                            st.session_state.generated_images.pop(idx)
                            st.rerun()
                    st.markdown("---")
    
    # TAB 4: Image Analysis
    with tab4:
        st.markdown("### Brand Fluency Analysis")
        st.markdown('<p style="color: #94a3b8;">Upload images to check alignment with your brand guidelines</p>', unsafe_allow_html=True)
        
        uploaded_file = st.file_uploader(
            "Upload an image to analyze",
            type=['png', 'jpg', 'jpeg', 'webp'],
            help="Upload a logo, social post, ad, or any brand material"
        )
        
        if uploaded_file:
            col1, col2 = st.columns([1, 1])
            
            with col1:
                st.markdown("**Uploaded Image:**")
                st.image(uploaded_file, use_container_width=True)
            
            with col2:
                st.markdown("**Guidelines Applied:**")
                if any(st.session_state.brand_guidelines.values()):
                    for key, value in st.session_state.brand_guidelines.items():
                        if value:
                            st.markdown(f"**{key}**: {value[:50]}...")
                else:
                    st.info("No guidelines set. Set them in the Guidelines tab for better analysis.")
                
                if st.button("🔍 Analyze Brand Fluency", type="primary", use_container_width=True):
                    if not grok_client:
                        st.warning("Vision analysis requires xAI API key. Please add XAI_API_KEY in Secrets.")
                    else:
                        with st.spinner("Analyzing with Grok Vision..."):
                            image_bytes = uploaded_file.getvalue()
                            image_base64 = base64.b64encode(image_bytes).decode('utf-8')
                            image_data_uri = f"data:image/{uploaded_file.type.split('/')[1]};base64,{image_base64}"
                            
                            analysis = analyze_image_with_guidelines(
                                grok_client,
                                image_data_uri,
                                st.session_state.brand_guidelines
                            )
                        
                        st.session_state.image_reviews.insert(0, {
                            'image': image_data_uri,
                            'filename': uploaded_file.name,
                            'analysis': analysis,
                            'guidelines': dict(st.session_state.brand_guidelines)
                        })
                        st.rerun()
        
        # Analysis results
        if st.session_state.image_reviews:
            st.markdown("---")
            st.markdown("### Analysis Results")
            
            for idx, review in enumerate(st.session_state.image_reviews):
                with st.expander(f"📋 {review['filename']}", expanded=(idx == 0)):
                    col1, col2 = st.columns([1, 2])
                    
                    with col1:
                        st.image(review['image'], use_container_width=True)
                    
                    with col2:
                        st.markdown(review['analysis'])
    
    # TAB 5: Brand Guidelines
    with tab5:
        st.markdown("### Brand Guidelines")
        st.markdown('<p style="color: #94a3b8;">Create, manage, and save your brand standards</p>', unsafe_allow_html=True)
        
        # AI Guidelines Builder
        with st.expander("🤖 AI Guidelines Builder", expanded=False):
            st.markdown("Let AI create comprehensive brand guidelines for you")
            
            col1, col2 = st.columns(2)
            
            with col1:
                brand_name = st.text_input("Brand Name", placeholder="e.g., TechFlow Solutions", key="builder_brand_name")
                industry = st.text_input("Industry", placeholder="e.g., Technology, Healthcare", key="builder_industry")
                target_audience = st.text_area("Target Audience", placeholder="Who are your ideal customers?", height=80, key="builder_target_audience")
            
            with col2:
                brand_personality = st.text_area("Brand Personality", placeholder="e.g., Innovative, trustworthy", height=80, key="builder_brand_personality")
                additional_context = st.text_area("Additional Context", placeholder="Any other relevant information", height=80, key="builder_additional_context")
            
            custom_directions = st.text_area(
                "Custom Directions (Optional)",
                placeholder="e.g., Focus on warm colors, use casual tone, emphasize sustainability",
                height=60,
                key="builder_custom_directions"
            )
            
            if st.button("✨ Generate Guidelines with AI", type="primary", use_container_width=True):
                if not brand_name or not industry:
                    st.warning("Please provide at least a brand name and industry.")
                else:
                    with st.spinner("Creating brand guidelines..."):
                        brand_info = {
                            'brand_name': brand_name,
                            'industry': industry,
                            'target_audience': target_audience,
                            'brand_personality': brand_personality,
                            'additional_context': additional_context,
                            'custom_directions': custom_directions
                        }
                        
                        generated = generate_brand_guidelines(gemini_client, brand_info)
                        
                        if generated:
                            st.session_state.brand_guidelines = generated
                            st.success("Guidelines generated! Review and edit below.")
                            st.rerun()
        
        # Manual guidelines editing
        st.markdown("### Edit Guidelines")
        
        col1, col2 = st.columns(2)
        
        with col1:
            brand_colors = st.text_area(
                "Brand Colors",
                value=st.session_state.brand_guidelines.get('Brand Colors', ''),
                placeholder="e.g., Primary: #0066CC (Blue), Secondary: #FF6B35",
                height=100
            )
            typography = st.text_area(
                "Typography",
                value=st.session_state.brand_guidelines.get('Typography', ''),
                placeholder="e.g., Headings: Montserrat Bold",
                height=100
            )
            tone_voice = st.text_area(
                "Tone & Voice",
                value=st.session_state.brand_guidelines.get('Tone & Voice', ''),
                placeholder="e.g., Professional yet approachable",
                height=100
            )
        
        with col2:
            visual_style = st.text_area(
                "Visual Style",
                value=st.session_state.brand_guidelines.get('Visual Style', ''),
                placeholder="e.g., Minimalist design, clean lines",
                height=100
            )
            logo_usage = st.text_area(
                "Logo Usage",
                value=st.session_state.brand_guidelines.get('Logo Usage', ''),
                placeholder="e.g., Minimum size 40px, clear space required",
                height=100
            )
            other_guidelines = st.text_area(
                "Other Guidelines",
                value=st.session_state.brand_guidelines.get('Other Guidelines', ''),
                placeholder="e.g., Photography style, iconography",
                height=100
            )
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("💾 Save to Session", use_container_width=True):
                st.session_state.brand_guidelines = {
                    'Brand Colors': brand_colors,
                    'Typography': typography,
                    'Tone & Voice': tone_voice,
                    'Visual Style': visual_style,
                    'Logo Usage': logo_usage,
                    'Other Guidelines': other_guidelines
                }
                st.success("Guidelines saved to session!")
        
        with col2:
            current_guidelines_for_export = {
                'Brand Colors': brand_colors,
                'Typography': typography,
                'Tone & Voice': tone_voice,
                'Visual Style': visual_style,
                'Logo Usage': logo_usage,
                'Other Guidelines': other_guidelines
            }
            export_md = generate_guidelines_export(current_guidelines_for_export, "markdown")
            st.download_button(
                label="📄 Export as Markdown",
                data=export_md,
                file_name="brand_guidelines.md",
                mime="text/markdown",
                use_container_width=True
            )
        
        with col3:
            export_txt = generate_guidelines_export(current_guidelines_for_export, "text")
            st.download_button(
                label="📝 Export as Text",
                data=export_txt,
                file_name="brand_guidelines.txt",
                mime="text/plain",
                use_container_width=True
            )
        
        # Database save section
        if supabase and st.session_state.get('current_user'):
            guideline_name = st.text_input("Name for database save", placeholder="e.g., Brand Guidelines 2025", key="save_name")
            if st.button("💾 Save to Database", type="primary", use_container_width=True):
                if not guideline_name:
                    st.warning("Please enter a name.")
                elif not any([brand_colors, typography, tone_voice, visual_style, logo_usage, other_guidelines]):
                    st.warning("Please fill in at least one guideline field.")
                else:
                    current_guidelines = {
                        'Brand Colors': brand_colors,
                        'Typography': typography,
                        'Tone & Voice': tone_voice,
                        'Visual Style': visual_style,
                        'Logo Usage': logo_usage,
                        'Other Guidelines': other_guidelines
                    }
                    if save_brand_guidelines(supabase, guideline_name, current_guidelines):
                        st.success(f"Saved '{guideline_name}' to database!")
        elif not st.session_state.get('current_user'):
            st.info("Sign in to save guidelines to the database.")
        
        # Load saved guidelines
        if supabase and st.session_state.get('current_user'):
            st.markdown("---")
            st.markdown("### Saved Guidelines")
            
            saved = load_brand_guidelines(supabase)
            
            if saved:
                for item in saved:
                    with st.container():
                        col1, col2, col3 = st.columns([3, 1, 1])
                        
                        with col1:
                            st.markdown(f"**{item['name']}**")
                            if item.get('created_at'):
                                try:
                                    date_obj = datetime.fromisoformat(item['created_at'].replace('Z', '+00:00'))
                                    st.caption(f"Created: {date_obj.strftime('%Y-%m-%d')}")
                                except:
                                    pass
                        
                        with col2:
                            if st.button("📥 Load", key=f"load_{item['id']}"):
                                st.session_state.brand_guidelines = item['guidelines']
                                st.success(f"Loaded '{item['name']}'")
                                st.rerun()
                        
                        with col3:
                            if st.button("🗑️", key=f"del_{item['id']}"):
                                if delete_brand_guidelines(supabase, item['id']):
                                    st.success("Deleted!")
                                    st.rerun()
                        
                        st.markdown("---")
            else:
                st.info("No saved guidelines yet. Create and save some above!")

if __name__ == "__main__":
    main()
