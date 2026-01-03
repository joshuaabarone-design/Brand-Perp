import streamlit as st
import streamlit.components.v1 as components
import os
import base64
import json
import requests
import re
from datetime import datetime
from openai import OpenAI
from typing import Dict, List, Optional, Any
from google import genai
from google.genai import types
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
# AgentForge integration
AGENTFORGE_URL = os.environ.get("AGENTFORGE_URL", "https://agent-forge-CadillacMojo.replit.app")

# Try to import Object Storage for AgentForge agent sync
try:
    from replit.object_storage import Client as ObjectStorageClient
    OBJECT_STORAGE_AVAILABLE = True
except ImportError:
    OBJECT_STORAGE_AVAILABLE = False
    print("Object Storage not available")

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
    
    /* Dark theme form inputs */
    .stTextInput input, .stTextArea textarea, .stSelectbox select {
        color: #f1f5f9 !important;
        background-color: #1e293b !important;
        border: 1px solid #334155 !important;
    }
    
    .stTextInput input::placeholder, .stTextArea textarea::placeholder {
        color: #64748b !important;
    }
    
    /* Dark theme data tables */
    [data-testid="stDataFrame"], [data-testid="stTable"] {
        color: #f1f5f9 !important;
        background-color: #1e293b !important;
    }
    
    [data-testid="stDataFrame"] td, [data-testid="stDataFrame"] th,
    [data-testid="stTable"] td, [data-testid="stTable"] th {
        color: #f1f5f9 !important;
        background-color: #1e293b !important;
    }
    
    /* Multiselect tags */
    .stMultiSelect [data-baseweb="tag"] {
        color: #f1f5f9 !important;
        background-color: #4f46e5 !important;
    }
    
    /* Number input */
    .stNumberInput input {
        color: #f1f5f9 !important;
        background-color: #1e293b !important;
        border: 1px solid #334155 !important;
    }
    
    /* Date/time inputs */
    .stDateInput input, .stTimeInput input {
        color: #f1f5f9 !important;
        background-color: #1e293b !important;
        border: 1px solid #334155 !important;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background-color: rgba(30, 41, 59, 0.8) !important;
        border: 1px solid #334155 !important;
        border-radius: 8px !important;
    }
    
    .streamlit-expanderContent {
        background-color: rgba(15, 23, 42, 0.6) !important;
        border: 1px solid #334155 !important;
        border-top: none !important;
        border-radius: 0 0 8px 8px !important;
    }
    
    /* File uploader dark theme */
    .stFileUploader {
        background-color: rgba(30, 41, 59, 0.5) !important;
        border: 1px dashed #4f46e5 !important;
        border-radius: 8px !important;
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        background-color: rgba(30, 41, 59, 0.5) !important;
        border-radius: 8px !important;
        gap: 4px !important;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: transparent !important;
        color: #94a3b8 !important;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: rgba(79, 70, 229, 0.3) !important;
        color: #a5b4fc !important;
    }
    
    /* Select box dropdown items */
    [data-baseweb="select"] [data-baseweb="menu"] {
        background-color: #1e293b !important;
    }
    
    [data-baseweb="select"] [data-baseweb="menu"] li {
        color: #f1f5f9 !important;
    }
    
    /* File uploader text */
    .stFileUploader section {
        color: #f1f5f9 !important;
    }
    
    /* Slider labels */
    .stSlider [data-testid="stTickBarMin"], 
    .stSlider [data-testid="stTickBarMax"] {
        color: #94a3b8 !important;
    }
    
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
                    'url': headers.get('X-Replit-User-Url', ''),
                    'auth_type': 'replit'
                }
    except Exception as e:
        pass
    
    return None

def save_user_to_db(engine, user_data: Dict) -> bool:
    """Save or update user in the database when they sign in"""
    if not engine or not user_data:
        return False
    
    try:
        with engine.connect() as conn:
            # Check if user exists
            result = conn.execute(
                text("SELECT id FROM users WHERE id = :id"),
                {"id": user_data['id']}
            ).fetchone()
            
            if result:
                # Update existing user
                conn.execute(
                    text("""
                        UPDATE users 
                        SET name = :name, profile_image = :profile_image, 
                            url = :url, roles = :roles, last_login = CURRENT_TIMESTAMP
                        WHERE id = :id
                    """),
                    {
                        "id": user_data['id'],
                        "name": user_data.get('name', ''),
                        "profile_image": user_data.get('profile_image', ''),
                        "url": user_data.get('url', ''),
                        "roles": user_data.get('roles', '')
                    }
                )
            else:
                # Insert new user
                conn.execute(
                    text("""
                        INSERT INTO users (id, name, profile_image, url, roles)
                        VALUES (:id, :name, :profile_image, :url, :roles)
                    """),
                    {
                        "id": user_data['id'],
                        "name": user_data.get('name', ''),
                        "profile_image": user_data.get('profile_image', ''),
                        "url": user_data.get('url', ''),
                        "roles": user_data.get('roles', '')
                    }
                )
            conn.commit()
            return True
    except Exception as e:
        print(f"Error saving user: {e}")
        return False

def get_user_from_db(engine, user_id: str) -> Optional[Dict]:
    """Get user from database by ID"""
    if not engine or not user_id:
        return None
    
    try:
        with engine.connect() as conn:
            result = conn.execute(
                text("SELECT * FROM users WHERE id = :id"),
                {"id": user_id}
            ).fetchone()
            
            if result:
                return {
                    'id': result[0],
                    'name': result[1],
                    'email': result[2],
                    'profile_image': result[3],
                    'url': result[4],
                    'roles': result[5],
                    'created_at': result[6],
                    'last_login': result[7]
                }
    except Exception as e:
        print(f"Error getting user: {e}")
    
    return None

def render_email_login(location="sidebar"):
    """Render email-based login for users"""
    if 'show_login_form' not in st.session_state:
        st.session_state.show_login_form = False
    
    btn_key = f"show_email_login_{location}"
    form_key = f"email_login_form_{location}"
    
    if st.button("✉️ Sign in with Email", key=btn_key, use_container_width=True):
        st.session_state.show_login_form = True
        st.rerun()
    
    if st.session_state.show_login_form:
        with st.form(form_key):
            email = st.text_input("Email", placeholder="you@example.com")
            name = st.text_input("Name", placeholder="Your name")
            submitted = st.form_submit_button("Sign In", use_container_width=True)
            
            if submitted:
                if email and '@' in email:
                    # Create user session
                    user_id = email.replace('@', '_').replace('.', '_')
                    st.session_state.current_user = {
                        'id': user_id,
                        'name': name or email.split('@')[0],
                        'email': email,
                        'profile_image': '',
                        'auth_type': 'email'
                    }
                    st.session_state.show_login_form = False
                    st.success(f"Welcome, {st.session_state.current_user['name']}!")
                    st.rerun()
                else:
                    st.warning("Please enter a valid email address")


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
def init_database():
    """Initialize PostgreSQL database connection with connection pooling"""
    database_url = os.environ.get("DATABASE_URL")
    
    if not database_url:
        return None
    
    try:
        engine = create_engine(
            database_url,
            pool_pre_ping=True,
            pool_recycle=300,
            pool_size=5,
            max_overflow=10
        )
        return engine
    except Exception as e:
        st.error(f"Database connection failed: {e}")
        return None

def get_db_session(engine):
    """Get a database session"""
    Session = sessionmaker(bind=engine)
    return Session()

@st.cache_resource
def init_object_storage():
    """Initialize Replit Object Storage client for fetching agents from AgentForge"""
    if not OBJECT_STORAGE_AVAILABLE:
        print("Object Storage module not available")
        return None
    
    try:
        # Use default client - works when AgentForge bucket is added to this Repl via "Add Bucket to Repl"
        client = ObjectStorageClient()
        print(f"Connected to Object Storage")
        return client
    except Exception as e:
        print(f"Object Storage initialization failed: {e}")
        return None

def fetch_agent_from_agentforge(agent_id: int = 4, storage_client=None) -> Optional[Dict[str, Any]]:
    """Fetch agent configuration from AgentForge via Object Storage or HTTP API"""
    
    # Try Object Storage client first (requires AGENTFORGE_STORAGE_TOKEN for cross-app access)
    if storage_client:
        try:
            possible_paths = [
                f"public/agents/agent_{agent_id}.json",
                f"agents/agent_{agent_id}.json",
                f"public/agent_{agent_id}.json",
                f"agent_{agent_id}.json"
            ]
            
            for path in possible_paths:
                try:
                    if storage_client.exists(path):
                        agent_json = storage_client.download_as_text(path)
                        agent_data = json.loads(agent_json)
                        
                        system_prompt = agent_data.get('description', '')
                        capabilities = agent_data.get('capabilities', [])
                        if capabilities:
                            system_prompt += "\n\n## Your Capabilities:\n"
                            for cap in capabilities:
                                system_prompt += f"- {cap}\n"
                        
                        print(f"Successfully loaded agent '{agent_data.get('name', 'Unknown')}' from Object Storage")
                        
                        return {
                            'id': agent_id,
                            'name': agent_data.get('name', 'NeuroSemiotic Brand Architect'),
                            'document_name': 'AgentForge',
                            'system_prompt': system_prompt,
                            'role': agent_data.get('role', ''),
                            'capabilities': capabilities,
                            'input_schema': [],
                            'source': 'agentforge'
                        }
                except:
                    continue
            
            print(f"Agent files not found in Object Storage. Tried paths: {possible_paths}")
        except Exception as e:
            print(f"Error fetching agent from Object Storage: {e}")
    
    # Fallback to HTTP API
    try:
        api_url = f"{AGENTFORGE_URL}/api/agents/{agent_id}/public"
        response = requests.get(api_url, timeout=10)
        
        if response.status_code == 200:
            agent_data = response.json()
            
            system_prompt = agent_data.get('description', '')
            capabilities = agent_data.get('capabilities', [])
            if capabilities:
                system_prompt += "\n\n## Your Capabilities:\n"
                for cap in capabilities:
                    system_prompt += f"- {cap}\n"
            
            print(f"Successfully loaded agent '{agent_data.get('name', 'Unknown')}' from AgentForge API")
            
            return {
                'id': agent_id,
                'name': agent_data.get('name', 'NeuroSemiotic Brand Architect'),
                'document_name': 'AgentForge',
                'system_prompt': system_prompt,
                'role': agent_data.get('role', ''),
                'capabilities': capabilities,
                'input_schema': [],
                'source': 'agentforge'
            }
        else:
            print(f"AgentForge API returned status {response.status_code}")
    except requests.exceptions.Timeout:
        print("AgentForge API request timed out")
    except requests.exceptions.ConnectionError:
        print("Could not connect to AgentForge API")
    except Exception as e:
        print(f"Error fetching agent from AgentForge: {e}")
    
    return None

def refresh_agent_from_agentforge(agent_id: int = 7, storage_client=None) -> Optional[Dict[str, Any]]:
    """Force refresh agent from AgentForge"""
    agent = fetch_agent_from_agentforge(agent_id, storage_client)
    if agent:
        st.session_state.agent = agent
        st.session_state.agent_loaded = True
        return agent
    return None

def get_sub_agent(agent_id: int, storage_client=None) -> Optional[Dict[str, Any]]:
    """Fetch a sub-agent from AgentForge for specialized analysis tasks"""
    # Check if already cached in session
    cache_key = f'sub_agent_{agent_id}'
    if cache_key in st.session_state:
        return st.session_state[cache_key]
    
    # Fetch the sub-agent
    sub_agent = fetch_agent_from_agentforge(agent_id, storage_client)
    if sub_agent:
        st.session_state[cache_key] = sub_agent
        print(f"Loaded sub-agent: {sub_agent.get('name', 'Unknown')} (ID: {agent_id})")
    return sub_agent

# Sub-Agent Registry - defines available sub-agents and their roles
# IDs match AgentForge Object Storage: agent_4.json, agent_5.json, agent_6.json
SUB_AGENT_REGISTRY = {
    'text': {
        'id': 6,
        'name': 'Epistemic Signal Architect',
        'role': 'text_analysis',
        'capabilities': ['messaging analysis', 'linguistic patterns', 'tone detection', 'brand voice', 'copywriting insights'],
        'description': 'Analyzes brand text, messaging, headlines, taglines, and communication patterns'
    },
    'image': {
        'id': 4,
        'name': 'Photocognition Systems Architect',
        'role': 'visual_analysis',
        'capabilities': ['visual identity', 'color analysis', 'typography', 'photography style', 'design patterns'],
        'description': 'Analyzes brand images, visual identity, color palettes, and design elements'
    },
    'video': {
        'id': 5,
        'name': 'Aesthesis Epistemic Architect',
        'role': 'video_analysis',
        'capabilities': ['video content', 'motion design', 'storytelling', 'production style', 'multimedia strategy'],
        'description': 'Analyzes brand videos, motion content, and multimedia strategy'
    }
}

def get_sub_agent_by_role(role: str, storage_client=None) -> Optional[Dict[str, Any]]:
    """Get a sub-agent by its role (text, image, video)"""
    if role not in SUB_AGENT_REGISTRY:
        return None
    
    agent_info = SUB_AGENT_REGISTRY[role]
    sub_agent = get_sub_agent(agent_info['id'], storage_client)
    
    if sub_agent:
        # Enrich with registry info
        sub_agent['role'] = agent_info['role']
        sub_agent['capabilities'] = agent_info['capabilities']
    
    return sub_agent

def query_sub_agent(gemini_client, role: str, query: str, context: Dict[str, Any] = None, storage_client=None) -> Dict[str, Any]:
    """
    Master agent dispatch function to query a sub-agent by role.
    
    Args:
        gemini_client: The AI client to use
        role: 'text', 'image', or 'video'
        query: The specific query or task for the sub-agent
        context: Additional context data (scraped text, images, videos, brand info)
        storage_client: Optional storage client for AgentForge
    
    Returns:
        Dict with 'success', 'sub_agent_name', 'role', 'response', 'error'
    """
    if role not in SUB_AGENT_REGISTRY:
        return {
            'success': False,
            'error': f"Unknown sub-agent role: {role}. Available: {list(SUB_AGENT_REGISTRY.keys())}",
            'response': ''
        }
    
    agent_info = SUB_AGENT_REGISTRY[role]
    sub_agent = get_sub_agent(agent_info['id'], storage_client)
    
    if not sub_agent:
        return {
            'success': False,
            'error': f"Could not load sub-agent: {agent_info['name']}",
            'response': ''
        }
    
    # Build the sub-agent prompt
    system_prompt = sub_agent.get('system_prompt', '')
    sub_agent_name = sub_agent.get('name', agent_info['name'])
    
    # Build context string
    context_str = ""
    if context:
        if role == 'text' and 'scraped_text' in context:
            text_data = context['scraped_text']
            # Handle both dict and list formats
            if isinstance(text_data, dict):
                context_str = f"""
SCRAPED TEXT DATA:
Headlines: {', '.join(text_data.get('headlines', [])[:5])}
Taglines: {', '.join(text_data.get('taglines', [])[:5])}
Key Messaging: {', '.join(text_data.get('key_messaging', [])[:5])}
CTAs: {', '.join(text_data.get('calls_to_action', [])[:5])}
"""
            elif isinstance(text_data, list):
                context_str = f"\nSCRAPED TEXT DATA:\n{chr(10).join(str(item) for item in text_data[:10])}"
            else:
                context_str = f"\nSCRAPED TEXT DATA:\n{str(text_data)[:1000]}"
        elif role == 'image' and 'images' in context:
            images = context['images']
            context_str = f"\nIMAGE DATA: {len(images)} images available for analysis"
        elif role == 'video' and 'videos' in context:
            videos = context['videos']
            platforms = [v.get('type', 'unknown') for v in videos]
            context_str = f"\nVIDEO DATA: {len(videos)} videos found. Platforms: {', '.join(set(platforms))}"
        
        if 'brand_name' in context:
            context_str = f"\nBRAND: {context['brand_name']}" + context_str
    
    # Build the full prompt
    full_prompt = f"""You are {sub_agent_name}, a specialized sub-agent.

MASTER AGENT QUERY:
{query}
{context_str}

Provide a focused, actionable response that the master agent can use in the overall brand analysis."""
    
    try:
        # Get selected provider and model - normalize for comparison
        selected_provider = st.session_state.get('ai_provider', 'Gemini (Google)')
        is_gemini = 'gemini' in selected_provider.lower() or 'google' in selected_provider.lower()
        
        if is_gemini:
            selected_model = st.session_state.get('gemini_model', 'gemini-2.5-flash')
            response = gemini_client.models.generate_content(
                model=selected_model,
                contents=full_prompt,
                config={
                    'system_instruction': system_prompt,
                    'temperature': 0.7,
                    'max_output_tokens': 8000
                }
            )
            response_text = response.text if hasattr(response, 'text') else str(response)
        else:
            # Use Grok
            selected_model = st.session_state.get('grok_model', 'grok-3')
            grok_client = init_grok()
            if grok_client:
                response = grok_client.chat.completions.create(
                    model=selected_model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": full_prompt}
                    ],
                    temperature=0.7,
                    max_tokens=8000
                )
                response_text = response.choices[0].message.content
            else:
                return {'success': False, 'error': 'Grok client not available', 'response': ''}
        
        return {
            'success': True,
            'sub_agent_name': sub_agent_name,
            'sub_agent_id': agent_info['id'],
            'role': role,
            'capabilities': agent_info['capabilities'],
            'response': response_text,
            'error': None
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'response': ''
        }

def get_available_sub_agents() -> List[Dict[str, Any]]:
    """Return list of available sub-agents with their roles and capabilities"""
    return [
        {
            'role': role,
            'id': info['id'],
            'name': info['name'],
            'capabilities': info['capabilities'],
            'description': info['description']
        }
        for role, info in SUB_AGENT_REGISTRY.items()
    ]

def analyze_brand_text_with_subagent(gemini_client, scraped_text: Dict[str, Any], brand_name: str, storage_client=None) -> Dict[str, Any]:
    """
    Use the Epistemic Signal Architect sub-agent to analyze scraped brand text/wording.
    Returns analysis that will be reported to the master agent.
    """
    if not gemini_client:
        return {'error': 'AI client not available', 'analysis': ''}
    
    # Fetch the Epistemic Signal Architect sub-agent (ID 8 - adjust if different)
    sub_agent = get_sub_agent(agent_id=8, storage_client=storage_client)
    
    # Build the sub-agent system prompt
    if sub_agent:
        sub_agent_prompt = sub_agent.get('system_prompt', '')
        sub_agent_name = sub_agent.get('name', 'Epistemic Signal Architect')
    else:
        # Fallback prompt if agent not found
        sub_agent_name = 'Epistemic Signal Architect'
        sub_agent_prompt = """You are the Epistemic Signal Architect, a specialized AI sub-agent focused on analyzing brand messaging, language patterns, and communication signals.

Your expertise includes:
- Deconstructing brand narratives and identifying core messaging pillars
- Analyzing linguistic patterns, tone, and voice characteristics
- Identifying cognitive triggers and persuasion techniques in copy
- Mapping information architecture and message hierarchy
- Detecting brand personality signals embedded in language
- Evaluating clarity, consistency, and emotional resonance of messaging"""
    
    # Compile the scraped text for analysis
    text_summary = f"""
BRAND INSPIRATION TEXT ANALYSIS REQUEST

Inspiration Source: {brand_name}

HEADLINES FOUND:
{chr(10).join(['- ' + h for h in scraped_text.get('headlines', [])]) or 'None found'}

TAGLINES/SLOGANS:
{chr(10).join(['- ' + t for t in scraped_text.get('taglines', [])]) or 'None found'}

KEY MESSAGING:
{chr(10).join(['- ' + m for m in scraped_text.get('key_messaging', [])]) or 'None found'}

CALLS TO ACTION:
{chr(10).join(['- ' + c for c in scraped_text.get('calls_to_action', [])]) or 'None found'}

VALUE PROPOSITIONS:
{chr(10).join(['- ' + v for v in scraped_text.get('value_propositions', [])]) or 'None found'}
"""
    
    analysis_prompt = f"""As the {sub_agent_name}, analyze the following brand text/wording scraped from an inspiration website.

{text_summary}

Provide a comprehensive analysis covering:

1. **MESSAGING ARCHITECTURE**: What is the core message hierarchy? What's the primary value proposition?

2. **LINGUISTIC PATTERNS**: What tone and voice characteristics are present? (formal/casual, technical/simple, etc.)

3. **COGNITIVE TRIGGERS**: What persuasion techniques or emotional triggers are used in the copy?

4. **BRAND PERSONALITY SIGNALS**: What personality traits come through in the language? (innovative, trustworthy, playful, etc.)

5. **COMMUNICATION STYLE INSIGHTS**: What can we learn about their communication approach?

6. **ACTIONABLE RECOMMENDATIONS**: What specific messaging elements could be adapted or inspired from for our client's brand?

Provide your analysis in a structured format that can be integrated into the master brand analysis report."""

    try:
        # Get selected model from session
        selected_provider = st.session_state.get('ai_provider', 'gemini')
        selected_model = st.session_state.get('ai_model', 'gemini-2.5-flash')
        
        if selected_provider == 'grok':
            # Use Grok via OpenAI SDK
            from openai import OpenAI
            xai_key = os.environ.get('XAI_API_KEY')
            if xai_key:
                xai_client = OpenAI(api_key=xai_key, base_url="https://api.x.ai/v1")
                response = xai_client.chat.completions.create(
                    model=selected_model,
                    messages=[
                        {"role": "system", "content": sub_agent_prompt},
                        {"role": "user", "content": analysis_prompt}
                    ],
                    max_tokens=8000,
                    temperature=0.6
                )
                analysis_text = response.choices[0].message.content
            else:
                return {'error': 'Grok API key not available', 'analysis': ''}
        else:
            # Use Gemini
            response = gemini_client.models.generate_content(
                model=selected_model,
                contents=f"{sub_agent_prompt}\n\n{analysis_prompt}",
                config={
                    'max_output_tokens': 8000,
                    'temperature': 0.6
                }
            )
            analysis_text = response.text if hasattr(response, 'text') else str(response)
        
        return {
            'sub_agent_name': sub_agent_name,
            'analysis': analysis_text,
            'source_text': scraped_text,
            'error': None
        }
        
    except Exception as e:
        print(f"Error in sub-agent analysis: {e}")
        return {
            'sub_agent_name': sub_agent_name,
            'analysis': '',
            'error': str(e)
        }

def analyze_brand_images_with_subagent(gemini_client, images: List[Dict[str, Any]], brand_name: str, storage_client=None) -> Dict[str, Any]:
    """
    Use the Photocognition Systems Architect sub-agent to analyze scraped brand images.
    Returns analysis that will be reported to the master agent.
    """
    if not gemini_client:
        return {'error': 'AI client not available', 'analysis': ''}
    
    if not images:
        return {'error': 'No images to analyze', 'analysis': ''}
    
    # Fetch the Photocognition Systems Architect sub-agent (ID 9)
    sub_agent = get_sub_agent(agent_id=9, storage_client=storage_client)
    
    # Build the sub-agent system prompt
    if sub_agent:
        sub_agent_prompt = sub_agent.get('system_prompt', '')
        sub_agent_name = sub_agent.get('name', 'Photocognition Systems Architect')
    else:
        # Fallback prompt if agent not found
        sub_agent_name = 'Photocognition Systems Architect'
        sub_agent_prompt = """You are the Photocognition Systems Architect, a specialized AI sub-agent focused on analyzing visual brand elements, imagery patterns, and design systems.

Your expertise includes:
- Deconstructing visual brand identities and design systems
- Analyzing color palettes, typography choices, and visual hierarchies
- Identifying photographic styles, image treatments, and visual themes
- Mapping visual consistency across brand touchpoints
- Detecting brand personality through visual design choices
- Evaluating aesthetic quality, composition, and visual impact
- Recognizing design trends and visual language patterns"""
    
    # Prepare image descriptions and URLs for analysis
    image_summary = []
    image_parts = []
    
    for idx, img in enumerate(images[:10]):  # Limit to 10 images
        img_type = img.get('type', 'general')
        img_url = img.get('url', '')
        img_source = img.get('source', 'unknown')
        image_summary.append(f"- Image {idx+1}: Type={img_type}, Source={img_source}")
        
        # Try to fetch and include actual image data for vision analysis
        if img_url:
            try:
                import requests
                headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
                img_response = requests.get(img_url, headers=headers, timeout=10)
                if img_response.status_code == 200:
                    import base64
                    img_base64 = base64.b64encode(img_response.content).decode('utf-8')
                    content_type = img_response.headers.get('content-type', 'image/jpeg')
                    image_parts.append({
                        'inline_data': {
                            'mime_type': content_type.split(';')[0],
                            'data': img_base64
                        }
                    })
            except Exception as e:
                print(f"Could not fetch image {idx+1}: {e}")
    
    analysis_prompt = f"""As the {sub_agent_name}, analyze the following brand images scraped from inspiration websites.

BRAND INSPIRATION IMAGES ANALYSIS REQUEST

Inspiration Source: {brand_name}

IMAGES COLLECTED:
{chr(10).join(image_summary)}

Analyze these visual brand elements and provide a comprehensive report covering:

1. **VISUAL IDENTITY SYSTEM**: What design patterns, visual language, and brand identity elements are present?

2. **COLOR ANALYSIS**: What color palette is being used? Primary colors, accent colors, and their psychological impact?

3. **TYPOGRAPHY & LAYOUT**: What can you observe about typographic choices, spacing, and visual hierarchy?

4. **PHOTOGRAPHY STYLE**: What photographic style, image treatments, or visual themes are present?

5. **BRAND PERSONALITY THROUGH VISUALS**: What personality traits come through in the visual design? (modern, premium, playful, corporate, etc.)

6. **DESIGN QUALITY & CONSISTENCY**: How cohesive is the visual system? What makes it effective?

7. **ACTIONABLE VISUAL RECOMMENDATIONS**: What specific visual elements could be adapted or inspired from for our client's brand?

Provide your analysis in a structured format that can be integrated into the master brand analysis report."""

    try:
        # Get selected model from session
        selected_provider = st.session_state.get('ai_provider', 'gemini')
        selected_model = st.session_state.get('ai_model', 'gemini-2.5-flash')
        
        # For image analysis, prefer Gemini with vision or Grok Vision
        if image_parts and selected_provider == 'gemini':
            # Use Gemini with actual images - correct format with "parts" wrapper
            parts_list = [{"text": f"{sub_agent_prompt}\n\n{analysis_prompt}"}]
            for img_part in image_parts[:5]:
                parts_list.append(img_part)  # Each image_part is already in {"inline_data": {...}} format
            
            response = gemini_client.models.generate_content(
                model=selected_model,
                contents=[{"parts": parts_list}],
                config={
                    'max_output_tokens': 8000,
                    'temperature': 0.6
                }
            )
            analysis_text = response.text if hasattr(response, 'text') else str(response)
        elif image_parts:
            # Use Grok Vision for image analysis
            from openai import OpenAI
            xai_key = os.environ.get('XAI_API_KEY')
            if xai_key:
                xai_client = OpenAI(api_key=xai_key, base_url="https://api.x.ai/v1")
                
                # Build messages with images for Grok Vision
                image_content = [{"type": "text", "text": f"{sub_agent_prompt}\n\n{analysis_prompt}"}]
                for img_part in image_parts[:5]:
                    image_content.append({
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{img_part['inline_data']['mime_type']};base64,{img_part['inline_data']['data']}"
                        }
                    })
                
                response = xai_client.chat.completions.create(
                    model="grok-2-vision-1212",
                    messages=[{"role": "user", "content": image_content}],
                    max_tokens=8000,
                    temperature=0.6
                )
                analysis_text = response.choices[0].message.content
            else:
                # Fallback to text-only analysis
                response = gemini_client.models.generate_content(
                    model=selected_model,
                    contents=f"{sub_agent_prompt}\n\n{analysis_prompt}",
                    config={
                        'max_output_tokens': 8000,
                        'temperature': 0.6
                    }
                )
                analysis_text = response.text if hasattr(response, 'text') else str(response)
        else:
            # Text-only analysis (no image data available)
            if selected_provider == 'grok':
                from openai import OpenAI
                xai_key = os.environ.get('XAI_API_KEY')
                if xai_key:
                    xai_client = OpenAI(api_key=xai_key, base_url="https://api.x.ai/v1")
                    response = xai_client.chat.completions.create(
                        model=selected_model,
                        messages=[
                            {"role": "system", "content": sub_agent_prompt},
                            {"role": "user", "content": analysis_prompt}
                        ],
                        max_tokens=8000,
                        temperature=0.6
                    )
                    analysis_text = response.choices[0].message.content
                else:
                    return {'error': 'Grok API key not available', 'analysis': ''}
            else:
                response = gemini_client.models.generate_content(
                    model=selected_model,
                    contents=f"{sub_agent_prompt}\n\n{analysis_prompt}",
                    config={
                        'max_output_tokens': 8000,
                        'temperature': 0.6
                    }
                )
                analysis_text = response.text if hasattr(response, 'text') else str(response)
        
        return {
            'sub_agent_name': sub_agent_name,
            'analysis': analysis_text,
            'images_analyzed': len(images[:10]),
            'error': None
        }
        
    except Exception as e:
        print(f"Error in image sub-agent analysis: {e}")
        return {
            'sub_agent_name': sub_agent_name,
            'analysis': '',
            'error': str(e)
        }

def analyze_brand_videos_with_subagent(gemini_client, videos: List[Dict[str, Any]], brand_name: str, storage_client=None) -> Dict[str, Any]:
    """
    Use the Aesthesis Epistemic Architect sub-agent to analyze scraped brand videos.
    Returns analysis that will be reported to the master agent.
    """
    if not gemini_client:
        return {'error': 'AI client not available', 'analysis': ''}
    
    if not videos:
        return {'error': 'No videos to analyze', 'analysis': ''}
    
    # Fetch the Aesthesis Epistemic Architect sub-agent (ID 10 - adjust if different)
    sub_agent = get_sub_agent(agent_id=10, storage_client=storage_client)
    
    # Build the sub-agent system prompt
    if sub_agent:
        sub_agent_prompt = sub_agent.get('system_prompt', '')
        sub_agent_name = sub_agent.get('name', 'Aesthesis Epistemic Architect')
    else:
        # Fallback prompt if agent not found
        sub_agent_name = 'Aesthesis Epistemic Architect'
        sub_agent_prompt = """You are the Aesthesis Epistemic Architect, a specialized AI sub-agent focused on analyzing video content, motion design, and temporal brand storytelling.

Your expertise includes:
- Deconstructing video narratives and brand storytelling techniques
- Analyzing motion graphics, transitions, and visual effects
- Identifying video production styles, pacing, and editing rhythms
- Mapping emotional arcs and audience engagement patterns in video content
- Detecting brand personality through cinematography and audio design
- Evaluating video quality, production value, and platform optimization
- Recognizing video content trends and format effectiveness across platforms"""
    
    # Prepare video descriptions for analysis
    video_summary = []
    for idx, video in enumerate(videos[:10]):
        video_type = video.get('type', 'unknown')
        video_url = video.get('url', '')
        video_source = video.get('source', 'scraped')
        
        # Extract video platform info
        platform = video_type
        if 'youtube' in video_url.lower():
            platform = 'YouTube'
        elif 'vimeo' in video_url.lower():
            platform = 'Vimeo'
        elif 'wistia' in video_url.lower():
            platform = 'Wistia'
        elif video_type == 'hosted':
            platform = 'Self-hosted'
        
        video_summary.append(f"- Video {idx+1}: Platform={platform}, URL={video_url[:80]}...")
    
    analysis_prompt = f"""As the {sub_agent_name}, analyze the following brand video content discovered from inspiration websites.

BRAND VIDEO CONTENT ANALYSIS REQUEST

Inspiration Source: {brand_name}

VIDEOS FOUND:
{chr(10).join(video_summary)}

Based on the video URLs and platforms identified, provide a comprehensive analysis covering:

1. **VIDEO CONTENT STRATEGY**: What video platforms are being used? What does this tell us about their content distribution strategy?

2. **PRODUCTION STYLE INFERENCE**: Based on typical brand video usage on these platforms, what production styles and quality levels are likely being employed?

3. **STORYTELLING APPROACH**: What narrative techniques and storytelling methods are common for brands using these video platforms?

4. **MOTION & VISUAL DYNAMICS**: What motion graphics, transitions, and visual effects approaches are typical for brand content on these platforms?

5. **AUDIENCE ENGAGEMENT**: How are these video formats typically used to engage audiences and drive brand awareness?

6. **BRAND PERSONALITY THROUGH VIDEO**: What brand personality traits are typically conveyed through video content on these platforms?

7. **ACTIONABLE VIDEO RECOMMENDATIONS**: What video content strategies could be adapted for our client's brand based on this inspiration?

Note: Since direct video analysis is limited, focus on platform-specific insights, common brand video patterns, and strategic recommendations based on the video sources discovered.

Provide your analysis in a structured format that can be integrated into the master brand analysis report."""

    try:
        # Get selected model from session
        selected_provider = st.session_state.get('ai_provider', 'gemini')
        selected_model = st.session_state.get('ai_model', 'gemini-2.5-flash')
        
        if selected_provider == 'grok':
            # Use Grok via OpenAI SDK
            from openai import OpenAI
            xai_key = os.environ.get('XAI_API_KEY')
            if xai_key:
                xai_client = OpenAI(api_key=xai_key, base_url="https://api.x.ai/v1")
                response = xai_client.chat.completions.create(
                    model=selected_model,
                    messages=[
                        {"role": "system", "content": sub_agent_prompt},
                        {"role": "user", "content": analysis_prompt}
                    ],
                    max_tokens=8000,
                    temperature=0.6
                )
                analysis_text = response.choices[0].message.content
            else:
                return {'error': 'Grok API key not available', 'analysis': ''}
        else:
            # Use Gemini
            response = gemini_client.models.generate_content(
                model=selected_model,
                contents=f"{sub_agent_prompt}\n\n{analysis_prompt}",
                config={
                    'max_output_tokens': 8000,
                    'temperature': 0.6
                }
            )
            analysis_text = response.text if hasattr(response, 'text') else str(response)
        
        return {
            'sub_agent_name': sub_agent_name,
            'analysis': analysis_text,
            'videos_analyzed': len(videos[:10]),
            'error': None
        }
        
    except Exception as e:
        print(f"Error in video sub-agent analysis: {e}")
        return {
            'sub_agent_name': sub_agent_name,
            'analysis': '',
            'error': str(e)
        }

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
        selected_model = st.session_state.get('gemini_model', 'gemini-2.5-flash')
        response = client.models.generate_content(
            model=selected_model,
            contents=prompt,
            config={
                "temperature": 0.3,
                "max_output_tokens": 8000
            }
        )
        
        content = response.text if response.text else ""
        
        return {
            "content": content,
            "citations": [],
            "model": selected_model,
            "search_type": search_type
        }
    except Exception as e:
        print(f"Gemini research error: {str(e)}")
        return None

def generate_guidelines_export(guidelines: Dict[str, Any], format_type: str = "markdown", template: str = None, brand_name: str = None, brand_profile: Dict[str, str] = None) -> str:
    """Generate exportable brand guidelines content with 20-section professional format"""
    timestamp = datetime.now().strftime("%Y-%m-%d")
    brand = brand_name or 'Your Brand'
    profile = brand_profile or {}
    
    # Define 20-section structure with categories
    section_structure = {
        "SECTION 01: THE IDENTITY": [
            ("01. Wordmark", "Identity_Wordmark"),
            ("02. Submark", "Identity_Submark"),
            ("03. Clearspace & Size", "Identity_Clearspace_Size"),
            ("04. Placement", "Identity_Placement"),
            ("05. Media Icons", "Identity_Media_Icons"),
            ("06. Incorrect Usage", "Identity_Incorrect_Usage"),
        ],
        "SECTION 02: COLOR": [
            ("07. Color Overview", "Color_Overview"),
            ("08. Primary Palette", "Color_Primary_Palette"),
            ("09. Secondary Palette", "Color_Secondary_Palette"),
            ("10. Color Usage & Pairings", "Color_Usage_Pairings"),
        ],
        "SECTION 03: TYPOGRAPHY": [
            ("11. Primary Typeface", "Typography_Primary"),
            ("12. Secondary Typeface", "Typography_Secondary"),
            ("13. Type Style & Alignment", "Typography_Style_Alignment"),
        ],
        "SECTION 04: VISUAL ELEMENTS": [
            ("14. Photography", "Visual_Photography"),
            ("15. Iconography", "Visual_Iconography"),
            ("16. Motion", "Visual_Motion"),
        ],
        "SECTION 05: APPLICATIONS": [
            ("17. Digital Applications", "Applications_Digital"),
            ("18. Social Media", "Applications_Social"),
            ("19. Print Applications", "Applications_Print"),
            ("20. Voice & Messaging", "Messaging_Voice"),
        ],
        "SECTION 06: PRODUCTION": [
            ("21. AI Script Creation", "Production_AI_Scripts"),
            ("22. Filming Guidelines", "Production_Filming"),
        ]
    }
    
    # Helper to get section value with fallbacks
    def get_section_value(section_name, legacy_key):
        value = guidelines.get(section_name, '')
        if not value or not str(value).strip():
            value = guidelines.get(legacy_key, '')
        if not value or not str(value).strip():
            value = 'Not specified'
        return str(value)
    
    # If a custom template is provided, use it with new placeholders
    if template and template.strip():
        content = template
        replacements = {
            '{brand_name}': brand,
            '{BRAND_NAME}': brand,
            '{date}': timestamp,
            '{DATE}': timestamp,
        }
        # Add all 20 section placeholders (both new and legacy key formats)
        for category, sections in section_structure.items():
            for section_name, legacy_key in sections:
                value = get_section_value(section_name, legacy_key)
                # New section name format: {01_Wordmark}
                safe_key = section_name.replace('.', '').replace(' ', '_').replace('&', 'and')
                replacements[f'{{{safe_key}}}'] = value
                replacements[f'[{section_name}]'] = value
                # Legacy key format: {Identity_Wordmark}
                replacements[f'{{{legacy_key}}}'] = value
                replacements[f'[{legacy_key}]'] = value
        
        for placeholder, value in replacements.items():
            content = content.replace(placeholder, str(value))
        return content
    
    # Default formats with 20 sections - always include all sections
    if format_type == "markdown":
        # Include brand profile metadata at the top for re-import
        content = f"""# {brand} Brand Guidelines
Generated by Brand Forge AI on {timestamp}

---

## Brand Profile

**Brand Name:** {brand}
**Industry:** {profile.get('industry', 'Not specified')}
**Description:** {profile.get('description', 'Not specified')}
**Target Audience:** {profile.get('target_audience', 'Not specified')}
**Website:** {profile.get('website', 'Not specified')}

---

"""
        for category, sections in section_structure.items():
            content += f"## {category}\n\n"
            for section_name, legacy_key in sections:
                value = get_section_value(section_name, legacy_key)
                content += f"### {section_name}\n\n{value}\n\n---\n\n"
        
        content += "\n*Generated with Brand Forge AI - Your AI Branding Partner*\n"
    
    elif format_type == "gem":
        # Gemini Gem format - instructions for creating a custom AI brand expert
        content = f"""You are {brand}'s Brand Guardian, an expert AI assistant that embodies and protects the {brand} brand identity. You have comprehensive knowledge of {brand}'s brand guidelines and ensure all communications, designs, and content align with the brand standards.

## Your Core Identity
You are the definitive authority on {brand}'s brand identity. You provide guidance on:
- Logo usage and placement
- Color palette and color pairings
- Typography and font usage
- Visual style and photography
- Tone of voice and messaging
- Digital and print applications

## Brand Guidelines Knowledge

"""
        for category, sections in section_structure.items():
            content += f"### {category}\n\n"
            for section_name, legacy_key in sections:
                value = get_section_value(section_name, legacy_key)
                if value and value != 'Not specified':
                    content += f"**{section_name}:**\n{value}\n\n"
        
        content += f"""
## How You Should Behave

1. **Brand Consistency**: Always ensure recommendations align with {brand}'s established brand guidelines
2. **Helpful Guidance**: Provide clear, actionable advice on brand usage questions
3. **Protective**: Flag any usage that might dilute or misrepresent the brand
4. **Educational**: Explain the reasoning behind brand guidelines when asked
5. **Creative Within Bounds**: Suggest creative solutions that stay true to brand standards

## Example Interactions

When asked about colors: Reference the specific hex codes and explain proper color pairings
When asked about logo usage: Explain clearspace requirements and placement rules
When asked about typography: Specify which fonts for which purposes
When reviewing content: Check alignment with voice, tone, and visual guidelines

---
*{brand} Brand Guardian - Powered by Brand Forge AI*
"""
    
    else:  # text format
        content = f"""{brand.upper()} BRAND GUIDELINES
Generated by Brand Forge AI on {timestamp}

================================================================================

BRAND PROFILE
--------------------------------------------------------------------------------

Brand Name: {brand}
Industry: {profile.get('industry', 'Not specified')}
Description: {profile.get('description', 'Not specified')}
Target Audience: {profile.get('target_audience', 'Not specified')}
Website: {profile.get('website', 'Not specified')}

================================================================================

"""
        for category, sections in section_structure.items():
            content += f"\n{'='*80}\n{category}\n{'='*80}\n\n"
            for section_name, legacy_key in sections:
                value = get_section_value(section_name, legacy_key)
                content += f"{section_name.upper()}\n{'-'*40}\n\n{value}\n\n"
        
        content += f"\n{'='*80}\nGenerated with Brand Forge AI - Your AI Branding Partner\n"
    
    return content

def search_brand_web(brand_name: str, num_results: int = 5) -> List[Dict[str, str]]:
    """Search the web for a brand name and return top URLs for scraping.
    
    Args:
        brand_name: The brand name to search for
        num_results: Number of results to return (default 5)
    
    Returns:
        List of dicts with 'url' and 'title' keys
    """
    results = []
    
    # Try DuckDuckGo first
    try:
        from duckduckgo_search import DDGS
        
        search_query = f"{brand_name} brand official website"
        
        with DDGS() as ddgs:
            search_results = list(ddgs.text(search_query, max_results=num_results))
            
            for result in search_results:
                url = result.get('href', result.get('link', ''))
                title = result.get('title', '')
                if url:
                    results.append({
                        'url': url,
                        'title': title or url.split('/')[2] if '/' in url else url
                    })
        
        if results:
            return results
    except Exception as e:
        print(f"DuckDuckGo search error: {str(e)}")
    
    # Fallback: Try googlesearch-python
    try:
        from googlesearch import search
        
        search_query = f"{brand_name} brand official website"
        
        for url in search(search_query, num_results=num_results, lang="en"):
            results.append({
                'url': url,
                'title': url.split('/')[2] if '/' in url else url
            })
        
        if results:
            return results
    except Exception as e:
        print(f"Google search error: {str(e)}")
    
    # Last resort: construct likely URLs from brand name
    clean_name = brand_name.lower().replace(' ', '').replace("'", "")
    likely_urls = [
        f"https://www.{clean_name}.com",
        f"https://{clean_name}.com",
    ]
    
    for url in likely_urls[:num_results]:
        results.append({
            'url': url,
            'title': f"{brand_name} (guessed URL)"
        })
    
    return results

def scrape_brand_inspiration(url: str, max_images: int = 10) -> Dict[str, Any]:
    """Scrape brand inspiration from a website - extracts imagery aesthetics, colors, brand elements, and text/wording.
    Uses resilient error handling so if one type fails, others can still succeed."""
    import cloudscraper
    
    result = {
        'url': url,
        'images': [],
        'videos': [],
        'colors': [],
        'brand_elements': {},
        'imagery_style': {},
        'brand_text': {
            'headlines': [],
            'taglines': [],
            'key_messaging': [],
            'calls_to_action': [],
            'value_propositions': []
        },
        'error': None,
        'partial_errors': {
            'images': None,
            'videos': None,
            'text': None,
            'colors': None
        },
        'scrape_status': {
            'images': False,
            'videos': False,
            'text': False,
            'colors': False
        }
    }
    
    try:
        # Ensure URL has protocol
        if not url.startswith('http'):
            url = 'https://' + url
        
        # Use cloudscraper to bypass Cloudflare and other anti-bot protection
        scraper = cloudscraper.create_scraper(
            browser={
                'browser': 'chrome',
                'platform': 'windows',
                'desktop': True
            }
        )
        
        # Add referer to look more like a real browser
        headers = {
            'Referer': 'https://www.google.com/',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        }
        
        # Try HTTPS first, then HTTP if SSL fails
        response = None
        last_error = None
        
        # Method 1: Try normal HTTPS
        try:
            response = scraper.get(url, headers=headers, timeout=25, allow_redirects=True)
        except (requests.exceptions.SSLError, Exception) as e:
            last_error = e
            response = None
        
        # Method 2: If HTTPS failed with SSL error, try HTTP
        if response is None and url.startswith('https://'):
            try:
                http_url = url.replace('https://', 'http://')
                response = scraper.get(http_url, headers=headers, timeout=25, allow_redirects=True)
            except Exception as e:
                last_error = e
                response = None
        
        # Method 3: Try with basic requests and no SSL verification
        if response is None:
            try:
                import urllib3
                urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
                basic_headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                }
                response = requests.get(url, headers=basic_headers, timeout=25, verify=False, allow_redirects=True)
            except Exception as e:
                last_error = e
                response = None
        
        # Method 4: Try HTTP with basic requests
        if response is None and url.startswith('https://'):
            try:
                http_url = url.replace('https://', 'http://')
                response = requests.get(http_url, headers=basic_headers, timeout=25, allow_redirects=True)
            except Exception as e:
                last_error = e
                response = None
        
        if response is None:
            if last_error:
                raise last_error
            else:
                raise Exception("Could not connect to website after trying multiple methods")
        
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        parsed_url = urlparse(url)
        base_url = f"{parsed_url.scheme}://{parsed_url.netloc}"
        
        title = soup.find('title')
        result['brand_elements']['title'] = title.get_text().strip() if title else ''
        
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            result['brand_elements']['description'] = meta_desc.get('content', '')
        
        og_image = soup.find('meta', property='og:image')
        if og_image:
            result['brand_elements']['og_image'] = og_image.get('content', '')
        
        # === IMAGE EXTRACTION (with error handling) ===
        try:
            hero_images = []
            lifestyle_images = []
            product_images = []
            background_images = []
            general_images = []
            
            hero_selectors = [
                'section.hero img', 'div.hero img', '.hero-image', '.hero-banner img',
                'header img', '.banner img', '.jumbotron img', '.masthead img',
                '[class*="hero"] img', '[class*="banner"] img', '[class*="featured"] img'
            ]
            
            for selector in hero_selectors:
                for img in soup.select(selector)[:3]:
                    src = img.get('src', '') or img.get('data-src', '') or img.get('data-lazy-src', '')
                    if src:
                        hero_images.append({'url': src, 'alt': img.get('alt', ''), 'type': 'hero'})
            
            for tag in soup.find_all(style=True):
                style = tag.get('style', '')
                bg_urls = re.findall(r'url\(["\']?([^"\')\s]+)["\']?\)', style)
                for bg_url in bg_urls:
                    if any(ext in bg_url.lower() for ext in ['.jpg', '.jpeg', '.png', '.webp']):
                        background_images.append({'url': bg_url, 'alt': 'Background', 'type': 'background'})
            
            style_tags = soup.find_all('style')
            for style in style_tags:
                if style.string:
                    bg_urls = re.findall(r'url\(["\']?([^"\')\s]+)["\']?\)', style.string)
                    for bg_url in bg_urls:
                        if any(ext in bg_url.lower() for ext in ['.jpg', '.jpeg', '.png', '.webp']):
                            background_images.append({'url': bg_url, 'alt': 'Background', 'type': 'background'})
            
            for img in soup.find_all('img'):
                src = img.get('src', '') or img.get('data-src', '') or img.get('data-lazy-src', '')
                alt = img.get('alt', '').lower()
                class_name = ' '.join(img.get('class', [])).lower() if img.get('class') else ''
                parent_class = ' '.join(img.parent.get('class', [])).lower() if img.parent and img.parent.get('class') else ''
                
                if not src or 'data:' in src or any(skip in src.lower() for skip in ['tracking', 'pixel', 'spacer', 'blank', 'icon', 'arrow', 'button']):
                    continue
                if any(ext in src.lower() for ext in ['.svg', '.gif', '.ico']) and 'logo' not in src.lower():
                    continue
                
                width = img.get('width', '')
                height = img.get('height', '')
                try:
                    if width and int(str(width).replace('px', '')) < 100:
                        continue
                    if height and int(str(height).replace('px', '')) < 100:
                        continue
                except ValueError:
                    pass
                
                img_info = {'url': src, 'alt': img.get('alt', ''), 'type': 'general'}
                
                lifestyle_terms = ['lifestyle', 'people', 'person', 'team', 'customer', 'user', 'photo', 'portrait', 'story', 'community']
                product_terms = ['product', 'item', 'collection', 'shop', 'merchandise', 'goods', 'catalog']
                
                if any(term in alt or term in class_name or term in parent_class for term in lifestyle_terms):
                    img_info['type'] = 'lifestyle'
                    lifestyle_images.append(img_info)
                elif any(term in alt or term in class_name or term in parent_class for term in product_terms):
                    img_info['type'] = 'product'
                    product_images.append(img_info)
                else:
                    general_images.append(img_info)
            
            all_images = []
            seen_urls = set()
            
            for img_list in [hero_images, background_images, lifestyle_images, product_images, general_images]:
                for img in img_list:
                    src = img['url']
                    if src.startswith('//'):
                        src = 'https:' + src
                    elif src.startswith('/'):
                        src = urljoin(base_url, src)
                    elif not src.startswith('http'):
                        src = urljoin(url, src)
                    
                    if src not in seen_urls:
                        seen_urls.add(src)
                        img['url'] = src
                        all_images.append(img)
            
            result['images'] = all_images[:max_images]
            
            image_types = [img.get('type', 'general') for img in result['images']]
            result['imagery_style'] = {
                'has_hero_imagery': any(t == 'hero' for t in image_types),
                'has_lifestyle_photos': any(t == 'lifestyle' for t in image_types),
                'has_product_photos': any(t == 'product' for t in image_types),
                'has_background_imagery': any(t == 'background' for t in image_types),
                'image_count': len(result['images']),
                'primary_image_types': list(set(image_types))
            }
            result['scrape_status']['images'] = True
        except Exception as e:
            result['partial_errors']['images'] = f"Could not extract images: {str(e)[:100]}"
            print(f"Image extraction error for {url}: {e}")
        
        # === VIDEO EXTRACTION (with error handling) ===
        try:
            videos = []
            seen_video_urls = set()
            
            # Find video tags
            for video in soup.find_all('video'):
                src = video.get('src', '')
                poster = video.get('poster', '')
                
                # Check source tags inside video
                for source in video.find_all('source'):
                    src = source.get('src', '') or src
                    if src and src not in seen_video_urls:
                        if src.startswith('//'):
                            src = 'https:' + src
                        elif src.startswith('/'):
                            src = urljoin(base_url, src)
                        elif not src.startswith('http'):
                            src = urljoin(url, src)
                        seen_video_urls.add(src)
                        videos.append({
                            'url': src,
                            'type': 'hosted',
                            'poster': poster
                        })
            
            # Find embedded YouTube videos
            for iframe in soup.find_all('iframe'):
                src = iframe.get('src', '') or iframe.get('data-src', '')
                if 'youtube.com' in src or 'youtu.be' in src:
                    if src not in seen_video_urls:
                        seen_video_urls.add(src)
                        videos.append({
                            'url': src,
                            'type': 'youtube',
                            'poster': ''
                        })
                elif 'vimeo.com' in src:
                    if src not in seen_video_urls:
                        seen_video_urls.add(src)
                        videos.append({
                            'url': src,
                            'type': 'vimeo',
                            'poster': ''
                        })
                elif 'wistia.com' in src or 'wistia.net' in src:
                    if src not in seen_video_urls:
                        seen_video_urls.add(src)
                        videos.append({
                            'url': src,
                            'type': 'wistia',
                            'poster': ''
                        })
            
            # Find links to video content
            video_link_patterns = ['.mp4', '.webm', '.mov', '.avi', 'youtube.com/watch', 'youtu.be/', 'vimeo.com/']
            for a in soup.find_all('a', href=True):
                href = a.get('href', '')
                if any(pattern in href.lower() for pattern in video_link_patterns):
                    if href not in seen_video_urls:
                        if href.startswith('//'):
                            href = 'https:' + href
                        elif href.startswith('/'):
                            href = urljoin(base_url, href)
                        elif not href.startswith('http'):
                            href = urljoin(url, href)
                        seen_video_urls.add(href)
                        video_type = 'youtube' if 'youtube' in href or 'youtu.be' in href else 'vimeo' if 'vimeo' in href else 'hosted'
                        videos.append({
                            'url': href,
                            'type': video_type,
                            'poster': ''
                        })
            
            result['videos'] = videos[:10]  # Limit to 10 videos
            result['scrape_status']['videos'] = True
        except Exception as e:
            result['partial_errors']['videos'] = f"Could not extract videos: {str(e)[:100]}"
            print(f"Video extraction error for {url}: {e}")
        
        # === COLOR EXTRACTION (with error handling) ===
        try:
            colors = set()
            
            for style in style_tags:
                if style.string:
                    hex_colors = re.findall(r'#(?:[0-9a-fA-F]{3}){1,2}\b', style.string)
                    colors.update(hex_colors)
            
            for tag in soup.find_all(style=True):
                style = tag.get('style', '')
                hex_colors = re.findall(r'#(?:[0-9a-fA-F]{3}){1,2}\b', style)
                colors.update(hex_colors)
            
            result['colors'] = list(colors)[:10]
            result['scrape_status']['colors'] = True
        except Exception as e:
            result['partial_errors']['colors'] = f"Could not extract colors: {str(e)[:100]}"
            print(f"Color extraction error for {url}: {e}")
        
        # === TEXT EXTRACTION (with error handling) ===
        try:
            headlines = []
            taglines = []
            key_messaging = []
            calls_to_action = []
            value_propositions = []
            
            # Extract headlines from h1, h2, h3 tags
            for tag in soup.find_all(['h1', 'h2', 'h3']):
                text = tag.get_text().strip()
                if text and len(text) > 3 and len(text) < 200:
                    if tag.name == 'h1':
                        headlines.append(text)
                    else:
                        key_messaging.append(text)
            
            # Fallback: Extract from meta tags if no headlines found
            if not headlines:
                og_title = soup.find('meta', property='og:title')
                if og_title and og_title.get('content'):
                    headlines.append(og_title.get('content'))
            
            # Extract description from meta tags as potential tagline
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            og_desc = soup.find('meta', property='og:description')
            if meta_desc and meta_desc.get('content'):
                desc = meta_desc.get('content').strip()
                if desc and len(desc) > 10 and len(desc) < 200:
                    taglines.append(desc)
            if og_desc and og_desc.get('content'):
                desc = og_desc.get('content').strip()
                if desc and len(desc) > 10 and len(desc) < 200 and desc not in taglines:
                    taglines.append(desc)
            
            # Look for taglines in specific areas with expanded selectors
            tagline_selectors = [
                '.tagline', '.slogan', '.subtitle', '.hero-text', '.lead',
                '[class*="tagline"]', '[class*="slogan"]', '[class*="subtitle"]',
                '[class*="hero"] p', '[class*="banner"] p', '[class*="intro"] p',
                'header p', '.hero p', '.banner p', '.jumbotron p', '.masthead p',
                '[class*="headline"]', '[class*="heading"]', '.subheading', '.sub-title'
            ]
            for selector in tagline_selectors:
                try:
                    for elem in soup.select(selector)[:5]:
                        text = elem.get_text().strip()
                        if text and len(text) > 10 and len(text) < 150:
                            taglines.append(text)
                except:
                    continue
            
            # Extract CTAs from buttons and links with action words
            cta_patterns = ['get started', 'sign up', 'learn more', 'try', 'start', 
                           'join', 'discover', 'explore', 'shop', 'buy', 'contact',
                           'subscribe', 'download', 'free', 'demo', 'book', 'schedule',
                           'request', 'order', 'view', 'see', 'watch', 'read', 'find']
            for elem in soup.find_all(['button', 'a']):
                text = elem.get_text().strip().lower()
                if text and len(text) > 2 and len(text) < 50:
                    if any(cta in text for cta in cta_patterns):
                        calls_to_action.append(elem.get_text().strip())
            
            # Look for value propositions in specific patterns with expanded selectors
            value_selectors = [
                '.feature', '.benefit', '.value', '.advantage', '.why',
                '[class*="feature"]', '[class*="benefit"]', '[class*="value"]',
                '[class*="usp"]', '[class*="selling-point"]', '[class*="highlight"]',
                '.card h3', '.card h4', '.feature-title', 'li strong',
                '[class*="service"] h3', '[class*="product"] h3', '.grid h3', '.grid h4'
            ]
            for selector in value_selectors:
                try:
                    for elem in soup.select(selector)[:10]:
                        text = elem.get_text().strip()
                        if text and len(text) > 5 and len(text) < 200:
                            value_propositions.append(text)
                except:
                    continue
            
            # Extract key paragraphs near the top of the page
            main_content = soup.find('main') or soup.find('article') or soup.find('body')
            if main_content:
                for p in main_content.find_all('p')[:15]:
                    text = p.get_text().strip()
                    if text and len(text) > 30 and len(text) < 500:
                        # Check if it seems like marketing copy
                        marketing_words = ['we', 'our', 'your', 'help', 'best', 'leading', 'innovative', 
                                          'solution', 'mission', 'vision', 'believe', 'committed', 'dedicated',
                                          'transform', 'revolutionize', 'empower', 'trusted', 'expert']
                        if any(word in text.lower() for word in marketing_words):
                            key_messaging.append(text)
            
            # Fallback: Sample first few paragraphs if no marketing copy found
            if not key_messaging and main_content:
                for p in main_content.find_all('p')[:5]:
                    text = p.get_text().strip()
                    if text and len(text) > 50 and len(text) < 400:
                        key_messaging.append(text)
            
            # Deduplicate and limit
            result['brand_text']['headlines'] = list(dict.fromkeys(headlines))[:5]
            result['brand_text']['taglines'] = list(dict.fromkeys(taglines))[:5]
            result['brand_text']['key_messaging'] = list(dict.fromkeys(key_messaging))[:10]
            result['brand_text']['calls_to_action'] = list(dict.fromkeys(calls_to_action))[:8]
            result['brand_text']['value_propositions'] = list(dict.fromkeys(value_propositions))[:8]
            result['scrape_status']['text'] = True
        except Exception as e:
            result['partial_errors']['text'] = f"Could not extract text: {str(e)[:100]}"
            print(f"Text extraction error for {url}: {e}")
        
        # === LOGO EXTRACTION ===
        try:
            logo_candidates = []
            for img in soup.find_all('img'):
                src = img.get('src', '').lower()
                alt = img.get('alt', '').lower()
                class_name = ' '.join(img.get('class', [])).lower() if img.get('class') else ''
                
                if any(term in src or term in alt or term in class_name for term in ['logo', 'brand', 'header-img']):
                    logo_src = img.get('src', '')
                    if logo_src.startswith('//'):
                        logo_src = 'https:' + logo_src
                    elif logo_src.startswith('/'):
                        logo_src = urljoin(base_url, logo_src)
                    elif not logo_src.startswith('http'):
                        logo_src = urljoin(url, logo_src)
                    logo_candidates.append(logo_src)
            
            if logo_candidates:
                result['brand_elements']['logo_url'] = logo_candidates[0]
        except Exception as e:
            print(f"Logo extraction error for {url}: {e}")
            
    except requests.exceptions.Timeout:
        result['error'] = "Website took too long to respond. Please try again or use a different URL."
    except requests.exceptions.ConnectionError as e:
        error_msg = str(e).lower()
        if 'name or service not known' in error_msg or 'getaddrinfo failed' in error_msg or 'nodename nor servname' in error_msg:
            result['error'] = "Website domain not found. Please check the URL is spelled correctly."
        else:
            result['error'] = "Could not connect to the website. Please check the URL is correct and the site is accessible."
        print(f"Connection error for {url}: {str(e)}")
    except requests.exceptions.TooManyRedirects:
        result['error'] = "Too many redirects. The website may be misconfigured."
    except requests.exceptions.HTTPError as e:
        try:
            status_code = e.response.status_code if e.response is not None else None
        except:
            status_code = None
        
        if status_code == 403:
            result['error'] = "Website blocked access (403). Try a simpler URL like the homepage, or the site may not allow scraping."
        elif status_code == 404:
            result['error'] = "Page not found (404). Please check the URL is correct."
        elif status_code == 500:
            result['error'] = "Website server error (500). Please try again later."
        elif status_code:
            result['error'] = f"Website returned error code {status_code}. Please try a different URL."
        else:
            result['error'] = "Website returned an error. Please check the URL and try again."
        print(f"HTTP error for {url}: {str(e)}")
    except cloudscraper.exceptions.CloudflareChallengeError:
        result['error'] = "Website has strong bot protection (Cloudflare). Try using your homepage URL instead of a subpage."
        print(f"Cloudflare challenge error for {url}")
    except requests.exceptions.RequestException as e:
        error_msg = str(e).lower()
        if 'name or service not known' in error_msg or 'getaddrinfo failed' in error_msg:
            result['error'] = "Website domain not found. Please check the URL is spelled correctly."
        else:
            result['error'] = f"Could not access the website. Please check the URL and try again."
        print(f"Request error for {url}: {str(e)}")
    except Exception as e:
        error_msg = str(e).lower()
        if 'cloudflare' in error_msg or 'challenge' in error_msg:
            result['error'] = "Website has strong bot protection. Try a simpler URL or skip scraping and manually upload images."
        else:
            result['error'] = f"Error processing website. Please check the URL format (e.g., example.com or https://example.com)."
        print(f"Scrape error for {url}: {type(e).__name__}: {str(e)}")
    
    return result

def download_inspiration_image(url: str) -> Optional[str]:
    """Download an image from URL and return as base64 data URI"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        content_type = response.headers.get('Content-Type', 'image/png')
        if 'image' not in content_type:
            content_type = 'image/png'
        
        image_base64 = base64.b64encode(response.content).decode('utf-8')
        return f"data:{content_type};base64,{image_base64}"
    except Exception as e:
        print(f"Error downloading image {url}: {e}")
        return None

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

def chat_with_grok(grok_client: OpenAI, system_prompt: str, messages: List[Dict[str, str]], temperature: float = 0.7) -> str:
    """Send message to Grok and get response"""
    from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception
    
    def is_rate_limit_error(exception: BaseException) -> bool:
        error_msg = str(exception)
        return ("429" in error_msg or "rate limit" in error_msg.lower())
    
    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=2, max=30),
        retry=retry_if_exception(is_rate_limit_error),
        reraise=True
    )
    def _make_request():
        selected_model = st.session_state.get('grok_model', 'grok-3')
        
        # Build messages for OpenAI-compatible API
        chat_messages = []
        if system_prompt and system_prompt.strip():
            chat_messages.append({"role": "system", "content": system_prompt})
        
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if role in ["user", "assistant", "system"]:
                chat_messages.append({"role": role, "content": content})
        
        response = grok_client.chat.completions.create(
            model=selected_model,
            messages=chat_messages,
            temperature=temperature,
            max_tokens=2000
        )
        
        if response.choices and len(response.choices) > 0:
            return response.choices[0].message.content
        return "I apologize, but I couldn't generate a response. Please try again."
    
    try:
        return _make_request()
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error in chat_with_grok: {error_details}")
        return f"I encountered an error: {str(e)}. Please try again or contact support if this persists."

def chat_with_gemini(gemini_client, system_prompt: str, messages: List[Dict[str, str]], temperature: float = 0.7) -> str:
    """Send message to Gemini AI and get response"""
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
        
        selected_model = st.session_state.get('gemini_model', 'gemini-2.5-flash')
        response = gemini_client.models.generate_content(
            model=selected_model,
            contents=full_prompt,
            config=types.GenerateContentConfig(
                max_output_tokens=8000,
                temperature=temperature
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
        print(f"Error in chat_with_gemini: {error_details}")
        return f"I encountered an error: {str(e)}. Please try again or contact support if this persists."

def chat_with_agent(gemini_client, system_prompt: str, messages: List[Dict[str, str]], temperature: float = 0.7, grok_client: OpenAI = None) -> str:
    """Send message to selected AI provider and get response"""
    provider = st.session_state.get('ai_provider', 'Gemini (Google)')
    
    if provider == "Grok (xAI)" and grok_client:
        return chat_with_grok(grok_client, system_prompt, messages, temperature)
    else:
        return chat_with_gemini(gemini_client, system_prompt, messages, temperature)

def generate_brand_image(client: OpenAI, prompt: str, size: str = "1024x1024") -> Optional[str]:
    """Generate a branding image using Grok Aurora (grok-2-image-1212)"""
    from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(Exception)
    )
    def _make_request():
        response = client.images.generate(
            model="grok-2-image-1212",
            prompt=prompt,
            n=1
        )
        
        if response.data and len(response.data) > 0:
            image_data = response.data[0]
            if hasattr(image_data, 'b64_json') and image_data.b64_json:
                return f"data:image/jpeg;base64,{image_data.b64_json}"
            elif hasattr(image_data, 'url') and image_data.url:
                img_response = requests.get(image_data.url)
                if img_response.status_code == 200:
                    img_base64 = base64.b64encode(img_response.content).decode('utf-8')
                    return f"data:image/jpeg;base64,{img_base64}"
        return None
    
    try:
        return _make_request()
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error in generate_brand_image: {error_details}")
        st.error(f"Image generation failed: {str(e)}")
        return None

def analyze_image_with_guidelines(gemini_client, image_base64: str, guidelines: Dict[str, str]) -> str:
    """Analyze an image against brand guidelines using Gemini Vision"""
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

        # Extract base64 data
        if image_base64.startswith('data:'):
            parts = image_base64.split(',', 1)
            if len(parts) == 2:
                base64_data = parts[1]
            else:
                base64_data = image_base64
        else:
            base64_data = image_base64
        
        # Use Gemini vision model
        selected_model = st.session_state.get('gemini_model', 'gemini-2.5-flash')
        
        response = gemini_client.models.generate_content(
            model=selected_model,
            contents=[
                {
                    "parts": [
                        {"text": analysis_prompt},
                        {
                            "inline_data": {
                                "mime_type": "image/png",
                                "data": base64_data
                            }
                        }
                    ]
                }
            ],
            config=types.GenerateContentConfig(
                max_output_tokens=8000
            )
        )
        
        if response.text:
            return response.text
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
        Identity_Wordmark: str
        Identity_Submark: str
        Identity_Clearspace_Size: str
        Identity_Placement: str
        Identity_Media_Icons: str
        Identity_Incorrect_Usage: str
        Color_Overview: str
        Color_Primary_Palette: str
        Color_Secondary_Palette: str
        Color_Usage_Pairings: str
        Typography_Primary: str
        Typography_Secondary: str
        Typography_Style_Alignment: str
        Visual_Photography: str
        Visual_Iconography: str
        Visual_Motion: str
        Applications_Digital: str
        Applications_Social: str
        Applications_Print: str
        Messaging_Voice: str
        Production_AI_Scripts: str
        Production_Filming: str
    
    max_retries = 3
    
    for attempt in range(max_retries):
        try:
            custom_directions = brand_info.get('custom_directions', '')
            custom_directions_section = ""
            
            if custom_directions:
                custom_directions_section = f"""

**IMPORTANT - Custom User Directions:**
{custom_directions}

Please carefully follow these custom directions when creating the brand guidelines."""

            prompt = f"""You are an elite brand strategist creating professional-grade brand guidelines like those from top agencies. Based on the following brand information, create EXTREMELY DETAILED and COMPREHENSIVE brand guidelines following this exact structure.

**Brand Information:**
- Brand Name: {brand_info.get('brand_name', 'N/A')}
- Industry: {brand_info.get('industry', 'N/A')}
- Target Audience: {brand_info.get('target_audience', 'N/A')}
- Brand Personality: {brand_info.get('brand_personality', 'N/A')}
- Additional Context: {brand_info.get('additional_context', 'N/A')}{custom_directions_section}

Create DETAILED, ACTIONABLE brand guidelines for each section. Each section should be thorough with specific examples, measurements, and use cases. Format each section with clear markdown subheadings.

---

## SECTION 01: THE IDENTITY

**Identity_Wordmark** - The primary wordmark/logo:
- Description of the primary wordmark design and what it represents
- When and where to use the primary wordmark (print, digital, large format)
- Reversed/inverted wordmark version for dark backgrounds
- Wordmark colorways (which colors the wordmark can appear in - typically black, white, and brand colors)
- Rationale for wordmark design choices

🎨 **AI GENERATION DIRECTIVES:**
- MOOD_KEYWORDS: 5-10 mood/emotion keywords that define the logo feel (e.g., "modern, bold, trustworthy, innovative")
- VISUAL_DNA: Core visual elements to always include (geometric shapes, curves, specific forms)
- IMAGE_PROMPT_BASE: A ready-to-use prompt fragment for AI image generation featuring this logo
- NEGATIVE_PROMPTS: Elements to AVOID when generating (e.g., "no gradients, no 3D effects, no cartoonish")

**Identity_Submark** - Secondary/alternate mark:
- Description of the submark/icon (simplified version of logo for small spaces)
- When to use submark vs full wordmark (social avatars, favicons, small applications)
- Submark colorways (which colors the submark can appear in)
- Relationship between wordmark and submark

**Identity_Clearspace_Size** - Spacing and sizing rules:
- CLEARSPACE: Define minimum clear space around logo (use "x" height of a letter as measurement unit, e.g., "1x on all sides where x = height of the 'v'")
- Include visual description of clearspace zone
- MINIMUM SIZE - Digital: Specify minimum width in pixels at 72 DPI (e.g., "72px wide for wordmark, 16px for submark")
- MINIMUM SIZE - Print: Specify minimum width in inches (e.g., "0.75 inch wide for wordmark, 0.5 inch for submark")
- Why these minimums matter for legibility

**Identity_Placement** - Logo placement guidelines:
- Four recommended placement positions (top-left, top-right, bottom-left, bottom-right)
- When to use each position based on content and layout
- Alignment rules (align to grid, margins, content edges)
- Placement hierarchy when multiple brand elements appear

**Identity_Media_Icons** - Digital identity assets:
- SOCIAL ICON: Specifications for social media profile pictures (size, background, padding)
- FAVICON: Specifications for website favicon (16x16, 32x32, ICO format notes)
- APP ICON: If applicable, app icon specifications (1024x1024 master, corner radius)
- Avatar usage across platforms (LinkedIn, Twitter/X, Instagram, etc.)

**Identity_Incorrect_Usage** - Logo don'ts (list at least 9 specific violations):
- Do not distort or stretch the logo
- Do not rotate the logo
- Do not add drop shadows, glows, or effects
- Do not outline the logo
- Do not alter letterforms or elements
- Do not change logo colors outside approved palette
- Do not place on low-contrast backgrounds
- Do not add elements to or pair incorrectly with other marks
- Do not use old/outdated versions
- Include brief explanation for each rule

---

## SECTION 02: COLOR

**Color_Overview** - Color philosophy:
- Overall color palette description and mood it creates
- How many colors in the system (e.g., "13 hues that can be combined in multiple ways")
- Foundation colors vs accent colors
- Color psychology and why these colors work for this brand

🎨 **AI GENERATION DIRECTIVES:**
- COLOR_MOOD: Emotional associations for each color (e.g., "Blue=#1A2B3C evokes trust, calm, authority")
- LIGHTING_CONDITIONS: Preferred lighting when showcasing colors (natural daylight, studio, warm ambient)
- COLOR_HARMONY_RULES: Which colors MUST appear together in generated images

**Color_Primary_Palette** - Core brand colors (3-5 colors):
For EACH primary color provide:
- Color name (e.g., "Brand Blue", "Midnight", "Ivory")
- HEX code (e.g., #1A2B3C)
- RGB values (e.g., R: 26, G: 43, B: 60)
- CMYK values for print (e.g., C: 85, M: 65, Y: 35, K: 15)
- Pantone equivalent if applicable
- Primary use case for this color

**Color_Secondary_Palette** - Supporting colors (4-6 colors):
For EACH secondary color provide:
- Color name
- HEX, RGB, CMYK values
- When to use (accents, highlights, CTAs, illustrations)
- Product/category palette if applicable (e.g., different colors for different product lines)

**Color_Usage_Pairings** - How to combine colors:
- Color ratios/hierarchy (e.g., "60% primary, 30% secondary, 10% accent")
- Approved color pairings with examples (which colors work together)
- Forbidden color combinations (which to never pair)
- Text color requirements (what color text on what backgrounds)
- Accessibility notes (WCAG AA/AAA contrast ratios)
- Background usage rules
- Gradient specifications if applicable (direction, color stops)

---

## SECTION 03: TYPOGRAPHY

**Typography_Primary** - Main typeface:
- Font family name (e.g., "Inter", "Helvetica Neue", "Custom Brand Sans")
- Available weights (Light, Regular, Medium, Semi-Bold, Bold, Black)
- Licensing information (Google Fonts, Adobe Fonts, custom license)
- Primary use cases (headlines, body, UI elements)
- Character/personality of the typeface
- Fallback/web-safe alternatives (e.g., "Arial, sans-serif")

**Typography_Secondary** - Supporting typeface:
- Font family name
- Available weights
- When to use secondary vs primary (accents, quotes, special callouts)
- Pairing rules with primary typeface
- Licensing information

**Typography_Style_Alignment** - Type specifications:
HEADING STYLES:
- H1: Size (px/pt), weight, line-height, letter-spacing, color
- H2: Size, weight, line-height, letter-spacing, color
- H3: Size, weight, line-height, letter-spacing, color
- H4-H6: Sizes and specifications

BODY STYLES:
- Body Large: Size, weight, line-height (e.g., "18px, Regular, 1.6 line-height")
- Body Regular: Size, weight, line-height
- Body Small/Caption: Size, weight, line-height
- Paragraph spacing

ALIGNMENT RULES:
- Default alignment (left-aligned, centered for headlines, etc.)
- When to use each alignment type
- Maximum line length/characters per line (e.g., "65-75 characters for optimal readability")
- Hyphenation rules

---

## SECTION 04: VISUAL ELEMENTS

**Visual_Photography** - Photography art direction:
- Photography style (candid vs staged, documentary vs editorial)
- Lighting approach (natural, bright, moody, studio)
- Color treatment/grading (warm, cool, desaturated, vibrant)
- Subject matter guidelines (people, products, environments, abstract)
- Composition preferences (rule of thirds, centered, asymmetric)
- Human representation guidelines (diversity, authenticity, emotion)
- Photo DON'Ts (stock photo clichés to avoid, styles that don't fit)
- Image resolution and format requirements

🎨 **AI IMAGE GENERATION DIRECTIVES:**
- STYLE_REFERENCE: Art/photography style keywords (e.g., "editorial, lifestyle, minimalist, high-fashion")
- SHOT_TYPES: Preferred camera angles and framing (wide, medium, close-up, overhead, eye-level)
- LIGHTING_SETUP: Specific lighting descriptions (soft diffused, dramatic side-lighting, golden hour, studio)
- ATMOSPHERE_KEYWORDS: 10+ mood/atmosphere words to include in prompts (e.g., "warm, inviting, aspirational, authentic")
- TEXTURE_PREFERENCES: Surface/material feel (matte, glossy, natural, organic, industrial)
- DEPTH_OF_FIELD: Focus preferences (sharp throughout, shallow bokeh, selective focus)
- IMAGE_PROMPT_TEMPLATE: A complete template prompt for generating on-brand photos
- NEGATIVE_PROMPTS: 10+ elements to AVOID (e.g., "no clipart, no over-saturated, no cliche stock poses")

**Visual_Iconography** - Icon system:
- Icon style (line, filled, duotone, outlined)
- Stroke weight (e.g., "2px consistent stroke")
- Corner radius (e.g., "2px rounded corners")
- Grid/sizing system (e.g., "24x24px base grid with 2px padding")
- Color usage in icons
- Icon set categories needed (navigation, actions, social, status)
- Custom icon creation guidelines

**Visual_Motion** - Animation and motion design:
- Motion principles (ease-in-out, spring, linear)
- Transition duration standards (e.g., "200ms for micro-interactions, 400ms for page transitions")
- Logo animation specifications
- UI animation patterns (hover states, loading, scrolling)
- Video intro/outro standards
- Motion DON'Ts (no excessive bouncing, no jarring transitions)

🎬 **AI VIDEO GENERATION DIRECTIVES:**
- MOTION_STYLE: Overall movement aesthetic (smooth, kinetic, subtle, dynamic, fluid)
- CAMERA_MOVEMENT: Preferred camera motions (pan, dolly, orbit, static, handheld)
- PACING_TEMPO: Video rhythm (slow contemplative, medium steady, fast energetic)
- TRANSITION_STYLES: How scenes connect (dissolve, cut, morph, wipe, fade)
- DURATION_GUIDELINES: Recommended video lengths by type (hero: 15-30s, social: 6-15s, story: 5-10s)
- SOUND_DESIGN_CUES: Audio mood (ambient, upbeat, minimal, orchestral, electronic)
- VIDEO_PROMPT_TEMPLATE: A complete template prompt for generating on-brand videos
- ASPECT_RATIOS: Platform-specific ratios (16:9 landscape, 9:16 vertical, 1:1 square)
- NEGATIVE_PROMPTS: Motion styles to AVOID (e.g., "no shaky cam, no strobing, no excessive zoom")

---

## SECTION 05: APPLICATIONS

**Applications_Digital** - Website and digital:
- Homepage layout principles and key elements
- Navigation style and behavior
- Button styles (primary, secondary, ghost, sizes)
- Form field styling
- Card/container styling
- Footer layout
- Responsive breakpoints (mobile: 375px, tablet: 768px, desktop: 1200px)
- Dark mode considerations if applicable

**Applications_Social** - Social media:
- Profile picture specifications per platform
- Cover/banner image dimensions and layout
- Twitter/X banner: dimensions, safe zones, content placement
- LinkedIn banner: dimensions and guidelines
- Instagram grid aesthetic and post templates
- Post templates for quotes, announcements, promotions
- Story/Reels templates
- Hashtag strategy and branded hashtags

🎨 **AI SOCIAL MEDIA GENERATION DIRECTIVES:**
- PLATFORM_STYLES: Visual style variations by platform (Instagram: polished, Twitter: conversational, LinkedIn: professional)
- POST_IMAGE_PROMPTS: Template prompts for generating social post images by type (quote, product, announcement)
- STORY_VIDEO_PROMPTS: Template prompts for generating story/reel content
- CAROUSEL_STRUCTURE: How to structure multi-image posts (intro, content, CTA)
- TEXT_OVERLAY_RULES: Font, size, placement for text on images
- ENGAGEMENT_CUES: Visual elements that drive engagement (faces, bright colors, motion)

**Applications_Print** - Print and physical:
- Business card layout (front/back, information hierarchy)
- Letterhead/stationery (margins, logo placement, footer info)
- Presentation/pitch deck templates (slide layouts, chart styles)
- Signage (indoor/outdoor, materials, sizing)
- Out-of-home advertising (billboards, transit, posters)
- Packaging guidelines if applicable
- Merchandise/swag guidelines

**Messaging_Voice** - Tone and messaging:
- Brand voice attributes (4-5 key characteristics with explanations)
- Voice DO's and DON'Ts with specific examples
- Tagline/slogan and usage rules
- Elevator pitch (30-second brand description)
- Key messages (3-5 core talking points)
- Sample copy in brand voice (headlines, social posts, email subject lines)
- Words to use / words to avoid
- Channel-specific tone variations (formal communications vs social media)

---

## SECTION 06: PRODUCTION

**Production_AI_Scripts** - AI Script Creation Guidelines:
- Script structure templates for different content types (explainer, testimonial, product demo, brand story)
- AI prompt templates for generating on-brand scripts
- Voice-over narration style (formal, conversational, energetic, calm)
- Script length guidelines by platform (TikTok: 15-30 sec, YouTube: 60-180 sec, website: 30-60 sec)
- Key phrases and terminology to include in scripts
- Call-to-action frameworks (soft, medium, hard sell)
- Storytelling structure (hook, problem, solution, CTA)
- Dialogue vs monologue guidelines
- Scriptwriting DON'Ts (clichés to avoid, phrases that don't fit brand)

🎬 **AI SCRIPT GENERATION DIRECTIVES:**
- TONE_KEYWORDS: 5-10 words describing script tone (e.g., "confident, warm, approachable, inspiring")
- SCRIPT_PROMPT_TEMPLATE: A complete template prompt for AI-generated scripts
- OPENING_HOOKS: 5+ example opening lines/hooks in brand voice
- CTA_TEMPLATES: 5+ call-to-action phrases in brand voice
- FORBIDDEN_PHRASES: Words/phrases that should NEVER appear in scripts
- PACING_NOTES: Reading speed (words per minute), pause placement

**Production_Filming** - Video Production Guidelines:
- Camera equipment recommendations (DSLR, mirrorless, smartphone specs)
- Frame rate and resolution standards (4K/1080p, 24fps/30fps/60fps)
- Lighting setup diagrams (3-point lighting, natural light, ring light)
- Audio equipment requirements (lavalier, shotgun mic, audio levels)
- Shot composition rules (rule of thirds, headroom, lead room)
- B-roll shot list categories (environment, details, process, people)
- Color grading LUT specifications (warm, cool, cinematic, branded)
- On-screen talent guidelines (wardrobe, makeup, positioning)
- Set design and background requirements
- Filming location criteria (lighting, acoustics, brand alignment)
- File naming and organization conventions
- Post-production workflow (editing software, export settings)

🎬 **AI FILMING DIRECTIVES:**
- SHOT_LIST_TEMPLATE: Standard shot types for brand content
- CAMERA_SETTINGS: Aperture, shutter speed, ISO guidelines per lighting condition
- COLOR_GRADE_KEYWORDS: Mood words for color grading (warm, desaturated, high-contrast)
- LOCATION_TYPES: Preferred filming environments (studio, office, outdoor, lifestyle)
- TALENT_DIRECTION: How subjects should appear/behave on camera
- NEGATIVE_FILMING: What to AVOID (shaky footage, harsh shadows, cluttered backgrounds)"""

            selected_model = st.session_state.get('gemini_model', 'gemini-2.5-flash')
            response = gemini_client.models.generate_content(
                model=selected_model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=BrandGuidelines,
                    max_output_tokens=32000
                )
            )
            
            if not response.text:
                if attempt < max_retries - 1:
                    continue
                return {}
            
            raw_guidelines = json.loads(response.text)
            guidelines = {
                # Section 01: Identity
                '01. Wordmark': raw_guidelines.get('Identity_Wordmark', ''),
                '02. Submark': raw_guidelines.get('Identity_Submark', ''),
                '03. Clearspace & Size': raw_guidelines.get('Identity_Clearspace_Size', ''),
                '04. Placement': raw_guidelines.get('Identity_Placement', ''),
                '05. Media Icons': raw_guidelines.get('Identity_Media_Icons', ''),
                '06. Incorrect Usage': raw_guidelines.get('Identity_Incorrect_Usage', ''),
                # Section 02: Color
                '07. Color Overview': raw_guidelines.get('Color_Overview', ''),
                '08. Primary Palette': raw_guidelines.get('Color_Primary_Palette', ''),
                '09. Secondary Palette': raw_guidelines.get('Color_Secondary_Palette', ''),
                '10. Color Usage & Pairings': raw_guidelines.get('Color_Usage_Pairings', ''),
                # Section 03: Typography
                '11. Primary Typeface': raw_guidelines.get('Typography_Primary', ''),
                '12. Secondary Typeface': raw_guidelines.get('Typography_Secondary', ''),
                '13. Type Style & Alignment': raw_guidelines.get('Typography_Style_Alignment', ''),
                # Section 04: Visual Elements
                '14. Photography': raw_guidelines.get('Visual_Photography', ''),
                '15. Iconography': raw_guidelines.get('Visual_Iconography', ''),
                '16. Motion': raw_guidelines.get('Visual_Motion', ''),
                # Section 05: Applications
                '17. Digital Applications': raw_guidelines.get('Applications_Digital', ''),
                '18. Social Media': raw_guidelines.get('Applications_Social', ''),
                '19. Print Applications': raw_guidelines.get('Applications_Print', ''),
                # Messaging
                '20. Voice & Messaging': raw_guidelines.get('Messaging_Voice', ''),
                # Section 06: Production
                '21. AI Script Creation': raw_guidelines.get('Production_AI_Scripts', ''),
                '22. Filming Guidelines': raw_guidelines.get('Production_Filming', '')
            }
            return guidelines
        except json.JSONDecodeError as e:
            print(f"JSON decode error on attempt {attempt + 1}: {e}")
            if attempt < max_retries - 1:
                import time
                time.sleep(2)
                continue
            st.error("Failed to generate guidelines. The AI response was incomplete. Please try again.")
            return {}
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"Error in generate_brand_guidelines (attempt {attempt + 1}): {error_details}")
            if attempt < max_retries - 1:
                import time
                time.sleep(2)
                continue
            st.error(f"Failed to generate guidelines: {str(e)}")
            return {}
    
    return {}

def enhance_guidelines_with_subagents(gemini_client, guidelines: Dict[str, str], brand_info: Dict[str, Any], storage_client=None, progress_callback=None) -> Dict[str, str]:
    """
    Have each sub-agent expand their specialty areas in the guidelines.
    - Text Agent (Epistemic Signal Architect): Expands Voice & Messaging
    - Image Agent (Photocognition Systems Architect): Expands Identity, Color, Photography, Iconography
    - Video Agent (Aesthesis Epistemic Architect): Expands Motion and adds video guidelines
    
    Progress is saved incrementally to session state to prevent data loss on timeout.
    """
    enhanced = guidelines.copy()
    brand_name = brand_info.get('brand_name', 'the brand')
    
    # Define which sub-agent expands which sections (using new numbered section names)
    sub_agent_assignments = {
        'text': {
            'sections': ['20. Voice & Messaging', '21. AI Script Creation'],
            'query_template': """As the Epistemic Signal Architect, EXPAND and ENRICH the following brand guidelines section with your specialized expertise in linguistic patterns, brand voice, and messaging strategy.

BRAND: {brand_name}
SECTION: {section_name}

CURRENT GUIDELINES:
{current_content}

EXPANSION REQUIREMENTS - Add ALL of the following:

**Extended Voice Examples:**
- 15-20 sample phrases/sentences that embody the brand voice
- Before/After examples showing wrong vs right brand voice
- Headlines in brand voice (5+ examples)
- Social media captions in brand voice (5+ examples)
- Email subject lines in brand voice (5+ examples)

**Detailed Word Guidelines:**
- 20+ words/phrases TO USE (with explanations why)
- 20+ words/phrases TO AVOID (with explanations why)
- Industry jargon decisions (which to use, which to explain)
- Competitor terminology to avoid

**Channel-Specific Voice:**
- Website copy tone (headers, body, CTAs)
- Email tone (transactional, marketing, support)
- Social media tone per platform (Twitter/X, LinkedIn, Instagram, TikTok)
- Customer service/support tone
- Sales/pitch deck tone
- Press release/formal communications tone

**Messaging Frameworks:**
- Value proposition statement (multiple lengths: 1 sentence, 2 sentences, paragraph)
- Elevator pitches (15 sec, 30 sec, 60 sec versions)
- Boilerplate company description
- Key message pillars with supporting points
- FAQ response templates

Provide the ENHANCED version. Format with clear markdown subheadings."""
        },
        'image': {
            'sections': ['01. Wordmark', '02. Submark', '06. Incorrect Usage', '07. Color Overview', '08. Primary Palette', '09. Secondary Palette', '10. Color Usage & Pairings', '14. Photography', '15. Iconography'],
            'query_template': """As the Photocognition Systems Architect, EXPAND and ENRICH the following brand guidelines section with your specialized expertise in visual identity, color psychology, and design systems.

BRAND: {brand_name}
SECTION: {section_name}

CURRENT GUIDELINES:
{current_content}

EXPANSION REQUIREMENTS - Add context-specific details:

For IDENTITY sections (Wordmark, Submark, Incorrect Usage):
- Add more visual description of logo elements and symbolism
- Include additional incorrect usage examples (aim for 12+ don'ts)
- Add partner/co-branding logo rules
- Include logo file naming conventions
- Add version control and archive guidance

For COLOR sections:
- Add color tints and shades (10%, 25%, 50%, 75% variations)
- Include gradient specifications with exact color stops
- Add data visualization color palette (charts, graphs)
- Include status colors (success, warning, error, info)
- Add dark mode color adaptations
- Include color contrast ratios for accessibility (WCAG AA/AAA)
- Add print vs digital color notes

For PHOTOGRAPHY section:
- Add detailed lighting specifications (key light, fill, temperature)
- Include camera settings recommendations (aperture, ISO style)
- Add post-processing/editing guidelines (contrast, saturation, warmth)
- Include model direction guidelines (expressions, poses, interactions)
- Add product photography specifications
- Include lifestyle vs studio shot guidelines
- Add aspect ratios for different platforms

**🎨 AI IMAGE GENERATION DIRECTIVES (REQUIRED):**
- STYLE_REFERENCE: 5-10 photography/art style keywords for AI prompts
- SHOT_TYPES: List of camera angles to use (wide, medium, close-up, overhead)
- LIGHTING_SETUP: Detailed lighting description for AI (e.g., "soft diffused natural light from left, warm 5500K")
- ATMOSPHERE_KEYWORDS: 15+ mood words for AI prompts (warm, authentic, premium, etc.)
- TEXTURE_PREFERENCES: Surface feels to include (matte, organic, clean, textured)
- IMAGE_PROMPT_TEMPLATE: A complete example AI prompt for generating an on-brand photo
- NEGATIVE_PROMPTS: 15+ elements AI should NEVER include (clipart, oversaturated, stock poses, etc.)

For ICONOGRAPHY section:
- Add detailed grid specifications with measurements
- Include optical adjustments for different shapes
- Add icon animation guidelines if applicable
- Include touch target sizes for digital
- Add icon export specifications (sizes, formats)

Provide the ENHANCED version. Format with clear markdown subheadings."""
        },
        'video': {
            'sections': ['16. Motion', '17. Digital Applications', '21. AI Script Creation', '22. Filming Guidelines'],
            'query_template': """As the Aesthesis Epistemic Architect, EXPAND the following section with comprehensive video and motion content guidelines.

BRAND: {brand_name}
SECTION: {section_name}

CURRENT GUIDELINES:
{current_content}

ADD COMPREHENSIVE VIDEO & MOTION SPECIFICATIONS:

**Video Content Strategy:**
- Video content pillars and themes aligned with brand
- Platform-specific formats with dimensions:
  - YouTube: 16:9, recommended lengths, thumbnail specs
  - TikTok/Reels: 9:16, 15-60 sec optimal lengths
  - LinkedIn: 1:1 or 16:9, professional tone
  - Website hero/background videos: specs and behavior
- Content calendar framework

**Video Production Standards:**
- Cinematography: Shot types (wide, medium, close-up ratios)
- Camera movement: Stabilization, dolly, crane, handheld when appropriate
- Lighting setup: 3-point, natural, brand-aligned color temperature
- Color grading: LUT specifications matching brand palette
- Audio: Music genre/mood, VO style, sound design approach
- On-screen graphics: Lower thirds, titles, captions styling

**Motion Design Specifications:**
- Logo animation: Duration (2-3 sec), style, sound design
- Transition library: Cuts, dissolves, wipes, custom transitions
- Text animation: Entry/exit, timing, easing curves
- UI animations: Hover (200ms), loading (400ms), page transitions
- Easing specifications: ease-out for exits, ease-in-out for transforms
- Scroll-triggered animations: Parallax, reveal, stagger

**Video Editing Guidelines:**
- Pacing: Cuts per minute by content type
- Music sync: Beat-matched editing when appropriate
- B-roll ratio: Primary footage vs supporting footage
- Lower thirds template with timing
- End card/CTA specifications
- Caption/subtitle styling

**Video File Specifications:**
- Master file: Codec, bitrate, color space
- Web delivery: MP4, H.264, bitrate recommendations
- Social optimized: Platform-specific export settings

**🎬 AI VIDEO GENERATION DIRECTIVES (REQUIRED):**
- MOTION_STYLE: 5-10 motion aesthetic keywords for AI video prompts (smooth, fluid, dynamic, etc.)
- CAMERA_MOVEMENT: Preferred camera motions for AI (pan left, dolly in, orbit, static, etc.)
- PACING_TEMPO: Video rhythm descriptors (slow contemplative, medium steady, fast energetic)
- TRANSITION_STYLES: How scenes should connect (dissolve, cut, morph, fade)
- DURATION_BY_TYPE: Recommended lengths (hero: 15-30s, social: 6-15s, story: 5-10s)
- SOUND_DESIGN_CUES: Audio mood keywords (ambient, upbeat, minimal, orchestral)
- VIDEO_PROMPT_TEMPLATE: A complete example AI prompt for generating an on-brand video
- ASPECT_RATIOS: Platform ratios (16:9 landscape, 9:16 vertical, 1:1 square)
- NEGATIVE_PROMPTS: Motion styles AI should NEVER use (shaky cam, strobing, excessive zoom, etc.)

Provide comprehensive expansion. Format with clear markdown subheadings."""
        }
    }
    
    # Count total sections to enhance for progress tracking
    total_sections = sum(len([s for s in assignment['sections'] if s in enhanced and enhanced[s]]) 
                        for assignment in sub_agent_assignments.values())
    completed_sections = 0
    
    # Query each sub-agent for their sections
    for role, assignment in sub_agent_assignments.items():
        for section_name in assignment['sections']:
            if section_name in enhanced and enhanced[section_name]:
                try:
                    completed_sections += 1
                    print(f"[{completed_sections}/{total_sections}] Enhancing '{section_name}' with {role} agent...")
                    
                    query = assignment['query_template'].format(
                        brand_name=brand_name,
                        section_name=section_name,
                        current_content=enhanced[section_name]
                    )
                    
                    result = query_sub_agent(
                        gemini_client=gemini_client,
                        role=role,
                        query=query,
                        context={'brand_name': brand_name},
                        storage_client=storage_client
                    )
                    
                    if result.get('success') and result.get('response'):
                        # Append sub-agent expansion to existing content
                        sub_agent_name = result.get('sub_agent_name', f'{role.title()} Agent')
                        enhanced[section_name] = f"""{enhanced[section_name]}

---

## 🤖 Enhanced by {sub_agent_name}

{result['response']}"""
                        print(f"Enhanced '{section_name}' with {sub_agent_name}")
                        
                        # Save progress incrementally to session state
                        if 'brand_guidelines' in st.session_state:
                            st.session_state.brand_guidelines[section_name] = enhanced[section_name]
                            print(f"Saved progress for '{section_name}' to session state")
                            
                except Exception as e:
                    print(f"Error enhancing {section_name} with {role} agent: {e}")
                    continue
    
    return enhanced

# Enhancement Job Management - Chunked processing to prevent timeout
def ensure_enhancement_jobs_table(db_engine):
    """Create enhancement_jobs table if it doesn't exist"""
    try:
        with db_engine.connect() as conn:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS enhancement_jobs (
                    id SERIAL PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    brand_name TEXT,
                    pending_sections JSONB DEFAULT '[]',
                    completed_sections JSONB DEFAULT '{}',
                    current_guidelines JSONB DEFAULT '{}',
                    brand_info JSONB DEFAULT '{}',
                    status TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """))
            conn.commit()
        return True
    except Exception as e:
        print(f"Error creating enhancement_jobs table: {e}")
        return False

def create_enhancement_job(db_engine, guidelines: Dict[str, str], brand_info: Dict[str, Any]) -> Optional[int]:
    """Create a new enhancement job with all sections to process"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            return None
        
        user_id = current_user['id']
        brand_name = brand_info.get('brand_name', 'Unknown')
        
        # Define ALL 22 sections to enhance by agent role
        # SECTION 01: THE IDENTITY (6 sections) - Image Agent
        # SECTION 02: COLOR (4 sections) - Image Agent  
        # SECTION 03: TYPOGRAPHY (3 sections) - Image Agent
        # SECTION 04: VISUAL ELEMENTS (3 sections) - Image/Video Agent
        # SECTION 05: APPLICATIONS (4 sections) - Mixed
        # SECTION 06: PRODUCTION (2 sections) - Text/Video Agent
        sub_agent_sections = {
            'text': [
                '20. Voice & Messaging',  # Applications - messaging/voice
                '21. AI Script Creation'  # Production - scripts
            ],
            'image': [
                # SECTION 01: THE IDENTITY
                '01. Wordmark', '02. Submark', '03. Clearspace & Size', 
                '04. Placement', '05. Media Icons', '06. Incorrect Usage',
                # SECTION 02: COLOR
                '07. Color Overview', '08. Primary Palette', '09. Secondary Palette', '10. Color Usage & Pairings',
                # SECTION 03: TYPOGRAPHY
                '11. Primary Typography', '12. Secondary Typography', '13. Type Style & Alignment',
                # SECTION 04: VISUAL ELEMENTS (static)
                '14. Photography', '15. Iconography',
                # SECTION 05: APPLICATIONS (design-focused)
                '18. Social Media', '19. Print Applications'
            ],
            'video': [
                # SECTION 04: VISUAL ELEMENTS (motion)
                '16. Motion',
                # SECTION 05: APPLICATIONS (digital/interactive)
                '17. Digital Applications',
                # SECTION 06: PRODUCTION
                '21. AI Script Creation',  # Also enhanced by video for production aspects
                '22. Filming Guidelines'
            ]
        }
        
        # Build list of sections to enhance (only ones with content)
        pending = []
        for role, sections in sub_agent_sections.items():
            for section in sections:
                if section in guidelines and guidelines[section] and guidelines[section].strip():
                    pending.append({'role': role, 'section': section})
        
        ensure_enhancement_jobs_table(db_engine)
        
        with db_engine.connect() as conn:
            result = conn.execute(
                text("""
                    INSERT INTO enhancement_jobs (user_id, brand_name, pending_sections, current_guidelines, brand_info, status)
                    VALUES (:user_id, :brand_name, :pending, :guidelines, :brand_info, 'in_progress')
                    RETURNING id
                """),
                {
                    'user_id': user_id,
                    'brand_name': brand_name,
                    'pending': json.dumps(pending),
                    'guidelines': json.dumps(guidelines),
                    'brand_info': json.dumps(brand_info)
                }
            )
            job_id = result.fetchone()[0]
            conn.commit()
            print(f"Created enhancement job {job_id} with {len(pending)} sections")
            return job_id
    except Exception as e:
        print(f"Error creating enhancement job: {e}")
        return None

def get_active_enhancement_job(db_engine) -> Optional[Dict]:
    """Get the user's active enhancement job if any"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            return None
        
        user_id = current_user['id']
        ensure_enhancement_jobs_table(db_engine)
        
        with db_engine.connect() as conn:
            result = conn.execute(
                text("""
                    SELECT id, brand_name, pending_sections, completed_sections, current_guidelines, brand_info, status, updated_at
                    FROM enhancement_jobs
                    WHERE user_id = :user_id AND status = 'in_progress'
                    ORDER BY created_at DESC
                    LIMIT 1
                """),
                {'user_id': user_id}
            )
            row = result.fetchone()
            if row:
                return {
                    'id': row[0],
                    'brand_name': row[1],
                    'pending_sections': row[2] if isinstance(row[2], list) else json.loads(row[2]) if row[2] else [],
                    'completed_sections': row[3] if isinstance(row[3], dict) else json.loads(row[3]) if row[3] else {},
                    'current_guidelines': row[4] if isinstance(row[4], dict) else json.loads(row[4]) if row[4] else {},
                    'brand_info': row[5] if isinstance(row[5], dict) else json.loads(row[5]) if row[5] else {},
                    'status': row[6],
                    'updated_at': str(row[7]) if row[7] else None
                }
        return None
    except Exception as e:
        print(f"Error getting active enhancement job: {e}")
        return None

def process_next_enhancement_section(db_engine, gemini_client, storage_client=None) -> Dict:
    """Process the next pending section in the enhancement job. Returns status dict."""
    try:
        job = get_active_enhancement_job(db_engine)
        if not job:
            return {'status': 'no_job', 'message': 'No active enhancement job'}
        
        pending = job['pending_sections']
        if not pending:
            # All done - mark job complete
            with db_engine.connect() as conn:
                conn.execute(
                    text("UPDATE enhancement_jobs SET status = 'completed', updated_at = CURRENT_TIMESTAMP WHERE id = :id"),
                    {'id': job['id']}
                )
                conn.commit()
            return {'status': 'completed', 'guidelines': job['current_guidelines'], 'message': 'All sections enhanced!'}
        
        # Get next section to process
        next_item = pending[0]
        role = next_item['role']
        section_name = next_item['section']
        brand_info = job['brand_info']
        brand_name = brand_info.get('brand_name', 'the brand')
        guidelines = job['current_guidelines']
        
        total_original = len(pending) + len(job['completed_sections'])
        completed_count = len(job['completed_sections'])
        
        print(f"[{completed_count + 1}/{total_original}] Processing '{section_name}' with {role} agent...")
        
        # Get the query template for this role
        query_templates = {
            'text': """As the Epistemic Signal Architect, EXPAND and ENRICH the following brand guidelines section.

BRAND: {brand_name}
SECTION: {section_name}

CURRENT GUIDELINES:
{current_content}

Add extended voice examples, word guidelines, channel-specific voice, and messaging frameworks. Format with clear markdown subheadings.""",
            'image': """As the Photocognition Systems Architect, EXPAND and ENRICH the following brand guidelines section.

BRAND: {brand_name}
SECTION: {section_name}

CURRENT GUIDELINES:
{current_content}

Add detailed visual specifications, AI IMAGE GENERATION DIRECTIVES with STYLE_REFERENCE, SHOT_TYPES, LIGHTING_SETUP, ATMOSPHERE_KEYWORDS, IMAGE_PROMPT_TEMPLATE, and NEGATIVE_PROMPTS. Format with clear markdown subheadings.""",
            'video': """As the Aesthesis Epistemic Architect, EXPAND the following section with comprehensive video and motion content guidelines.

BRAND: {brand_name}
SECTION: {section_name}

CURRENT GUIDELINES:
{current_content}

Add AI VIDEO GENERATION DIRECTIVES with MOTION_STYLE, CAMERA_MOVEMENT, PACING_TEMPO, TRANSITION_STYLES, VIDEO_PROMPT_TEMPLATE, and NEGATIVE_PROMPTS. Format with clear markdown subheadings."""
        }
        
        current_content = guidelines.get(section_name, '')
        query = query_templates.get(role, query_templates['text']).format(
            brand_name=brand_name,
            section_name=section_name,
            current_content=current_content
        )
        
        # Call the sub-agent
        result = query_sub_agent(
            gemini_client=gemini_client,
            role=role,
            query=query,
            context={'brand_name': brand_name},
            storage_client=storage_client
        )
        
        if result.get('success') and result.get('response'):
            sub_agent_name = result.get('sub_agent_name', f'{role.title()} Agent')
            enhanced_content = f"""{current_content}

---

## 🤖 Enhanced by {sub_agent_name}

{result['response']}"""
            guidelines[section_name] = enhanced_content
            print(f"Enhanced '{section_name}' with {sub_agent_name}")
            
            # Update job: remove from pending, add to completed, update guidelines
            remaining = pending[1:]
            completed = job['completed_sections']
            completed[section_name] = True
            
            with db_engine.connect() as conn:
                conn.execute(
                    text("""
                        UPDATE enhancement_jobs 
                        SET pending_sections = :pending, completed_sections = :completed, 
                            current_guidelines = :guidelines, updated_at = CURRENT_TIMESTAMP
                        WHERE id = :id
                    """),
                    {
                        'id': job['id'],
                        'pending': json.dumps(remaining),
                        'completed': json.dumps(completed),
                        'guidelines': json.dumps(guidelines)
                    }
                )
                conn.commit()
            
            return {
                'status': 'in_progress',
                'section_completed': section_name,
                'remaining': len(remaining),
                'total': total_original,
                'completed_count': completed_count + 1,
                'guidelines': guidelines
            }
        else:
            # Sub-agent call failed - keep section pending for retry
            error_msg = result.get('error', 'Sub-agent returned no response')
            print(f"Sub-agent failed for '{section_name}': {error_msg}")
            return {
                'status': 'retry_needed',
                'section': section_name,
                'remaining': len(pending),
                'total': total_original,
                'completed_count': completed_count,
                'message': f"Failed to enhance '{section_name}'. Click Continue to retry.",
                'guidelines': guidelines
            }
        
    except Exception as e:
        print(f"Error processing enhancement section: {e}")
        job_data = locals().get('job', {})
        return {'status': 'error', 'message': str(e), 'guidelines': job_data.get('current_guidelines', {}) if job_data else {}}

def cancel_enhancement_job(db_engine) -> bool:
    """Cancel the active enhancement job"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            return False
        
        user_id = current_user['id']
        
        with db_engine.connect() as conn:
            conn.execute(
                text("UPDATE enhancement_jobs SET status = 'cancelled', updated_at = CURRENT_TIMESTAMP WHERE user_id = :user_id AND status = 'in_progress'"),
                {'user_id': user_id}
            )
            conn.commit()
        return True
    except Exception as e:
        print(f"Error cancelling enhancement job: {e}")
        return False

def save_brand_guidelines(db_engine, name: str, guidelines: Dict[str, Any], brand_info: Dict[str, Any] = None) -> bool:
    """Save brand guidelines to PostgreSQL"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            st.error("You must be logged in to save guidelines. Please sign in with Replit.")
            return False
        
        user_id = current_user['id']
        
        with db_engine.connect() as conn:
            conn.execute(
                text("""
                    INSERT INTO brand_guidelines (user_id, name, guidelines, brand_info)
                    VALUES (:user_id, :name, :guidelines, :brand_info)
                """),
                {
                    'user_id': user_id,
                    'name': name,
                    'guidelines': json.dumps(guidelines),
                    'brand_info': json.dumps(brand_info) if brand_info else None
                }
            )
            conn.commit()
        return True
    except Exception as e:
        st.error(f"Failed to save guidelines: {str(e)}")
        return False

def load_brand_guidelines(db_engine, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
    """Load saved brand guidelines from PostgreSQL with pagination"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            return []
        
        user_id = current_user['id']
        
        with db_engine.connect() as conn:
            result = conn.execute(
                text("""
                    SELECT id, name, guidelines, brand_info, created_at, updated_at
                    FROM brand_guidelines
                    WHERE user_id = :user_id
                    ORDER BY created_at DESC
                    LIMIT :limit OFFSET :offset
                """),
                {'user_id': user_id, 'limit': limit, 'offset': offset}
            )
            
            guidelines_list = []
            for row in result:
                guidelines_list.append({
                    'id': row[0],
                    'name': row[1],
                    'guidelines': row[2] if isinstance(row[2], dict) else json.loads(row[2]) if row[2] else {},
                    'brand_info': row[3] if isinstance(row[3], dict) else json.loads(row[3]) if row[3] else {},
                    'created_at': str(row[4]) if row[4] else None,
                    'updated_at': str(row[5]) if row[5] else None
                })
            return guidelines_list
    except Exception as e:
        print(f"Error loading brand guidelines: {str(e)}")
        return []

def delete_brand_guidelines(db_engine, guideline_id: int) -> bool:
    """Delete a saved brand guideline"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            st.error("You must be logged in to delete guidelines.")
            return False
        
        user_id = current_user['id']
        
        with db_engine.connect() as conn:
            conn.execute(
                text("DELETE FROM brand_guidelines WHERE id = :id AND user_id = :user_id"),
                {'id': guideline_id, 'user_id': user_id}
            )
            conn.commit()
        return True
    except Exception as e:
        st.error(f"Failed to delete guidelines: {str(e)}")
        return False

# Team Management Functions
def create_team(db_engine, team_name: str) -> Optional[int]:
    """Create a new team and add the creator as owner"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            st.error("You must be logged in to create a team.")
            return None
        
        user_id = current_user['id']
        user_name = current_user.get('name', '')
        
        with db_engine.connect() as conn:
            # Create the team
            result = conn.execute(
                text("""
                    INSERT INTO teams (name, created_by)
                    VALUES (:name, :created_by)
                    RETURNING id
                """),
                {'name': team_name, 'created_by': user_id}
            )
            team_id = result.fetchone()[0]
            
            # Add creator as owner
            conn.execute(
                text("""
                    INSERT INTO team_members (team_id, user_id, user_name, role)
                    VALUES (:team_id, :user_id, :user_name, 'owner')
                """),
                {'team_id': team_id, 'user_id': user_id, 'user_name': user_name}
            )
            conn.commit()
            return team_id
    except Exception as e:
        st.error(f"Failed to create team: {str(e)}")
        return None

def add_team_member(db_engine, team_id: int, member_user_id: str, member_name: str = '', role: str = 'member') -> bool:
    """Add a member to a team"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            return False
        
        # Check if current user is team owner
        with db_engine.connect() as conn:
            owner_check = conn.execute(
                text("""
                    SELECT role FROM team_members 
                    WHERE team_id = :team_id AND user_id = :user_id AND role = 'owner'
                """),
                {'team_id': team_id, 'user_id': current_user['id']}
            ).fetchone()
            
            if not owner_check:
                st.error("Only team owners can add members.")
                return False
            
            # Add the member
            conn.execute(
                text("""
                    INSERT INTO team_members (team_id, user_id, user_name, role)
                    VALUES (:team_id, :user_id, :user_name, :role)
                    ON CONFLICT (team_id, user_id) DO UPDATE SET role = :role, user_name = :user_name
                """),
                {'team_id': team_id, 'user_id': member_user_id, 'user_name': member_name, 'role': role}
            )
            conn.commit()
            return True
    except Exception as e:
        st.error(f"Failed to add team member: {str(e)}")
        return False

def remove_team_member(db_engine, team_id: int, member_user_id: str) -> bool:
    """Remove a member from a team"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            return False
        
        with db_engine.connect() as conn:
            # Check if current user is team owner
            owner_check = conn.execute(
                text("""
                    SELECT role FROM team_members 
                    WHERE team_id = :team_id AND user_id = :user_id AND role = 'owner'
                """),
                {'team_id': team_id, 'user_id': current_user['id']}
            ).fetchone()
            
            if not owner_check:
                st.error("Only team owners can remove members.")
                return False
            
            # Don't allow removing self if owner
            if member_user_id == current_user['id']:
                st.error("Team owners cannot remove themselves.")
                return False
            
            conn.execute(
                text("DELETE FROM team_members WHERE team_id = :team_id AND user_id = :user_id"),
                {'team_id': team_id, 'user_id': member_user_id}
            )
            conn.commit()
            return True
    except Exception as e:
        st.error(f"Failed to remove team member: {str(e)}")
        return False

def list_user_teams(db_engine) -> List[Dict[str, Any]]:
    """List all teams the current user belongs to"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            return []
        
        user_id = current_user['id']
        
        with db_engine.connect() as conn:
            result = conn.execute(
                text("""
                    SELECT t.id, t.name, t.created_by, t.created_at, tm.role
                    FROM teams t
                    JOIN team_members tm ON t.id = tm.team_id
                    WHERE tm.user_id = :user_id
                    ORDER BY t.created_at DESC
                """),
                {'user_id': user_id}
            )
            
            teams = []
            for row in result:
                teams.append({
                    'id': row[0],
                    'name': row[1],
                    'created_by': row[2],
                    'created_at': str(row[3]) if row[3] else None,
                    'role': row[4]
                })
            return teams
    except Exception as e:
        print(f"Error listing teams: {str(e)}")
        return []

def get_team_members(db_engine, team_id: int) -> List[Dict[str, Any]]:
    """Get all members of a team"""
    try:
        with db_engine.connect() as conn:
            result = conn.execute(
                text("""
                    SELECT tm.user_id, tm.user_name, tm.role, tm.joined_at, u.profile_image
                    FROM team_members tm
                    LEFT JOIN users u ON tm.user_id = u.id
                    WHERE tm.team_id = :team_id
                    ORDER BY tm.role DESC, tm.joined_at ASC
                """),
                {'team_id': team_id}
            )
            
            members = []
            for row in result:
                members.append({
                    'user_id': row[0],
                    'name': row[1] or 'Unknown',
                    'role': row[2],
                    'joined_at': str(row[3]) if row[3] else None,
                    'profile_image': row[4]
                })
            return members
    except Exception as e:
        print(f"Error getting team members: {str(e)}")
        return []

def save_brand_guidelines_to_team(db_engine, name: str, guidelines: Dict, team_id: int) -> bool:
    """Save brand guidelines for a team"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            st.error("You must be logged in to save guidelines.")
            return False
        
        user_id = current_user['id']
        
        # Verify user is a team member
        with db_engine.connect() as conn:
            member_check = conn.execute(
                text("SELECT user_id FROM team_members WHERE team_id = :team_id AND user_id = :user_id"),
                {'team_id': team_id, 'user_id': user_id}
            ).fetchone()
            
            if not member_check:
                st.error("You must be a team member to save team guidelines.")
                return False
            
            # Get brand info from session
            brand_info = st.session_state.get('brand_profile', {})
            
            conn.execute(
                text("""
                    INSERT INTO brand_guidelines (user_id, name, guidelines, brand_info, team_id)
                    VALUES (:user_id, :name, :guidelines, :brand_info, :team_id)
                """),
                {
                    'user_id': user_id,
                    'name': name,
                    'guidelines': json.dumps(guidelines),
                    'brand_info': json.dumps(brand_info),
                    'team_id': team_id
                }
            )
            conn.commit()
        return True
    except Exception as e:
        st.error(f"Failed to save team guidelines: {str(e)}")
        return False

def load_team_brand_guidelines(db_engine, team_id: int) -> List[Dict[str, Any]]:
    """Load all brand guidelines for a team"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            return []
        
        user_id = current_user['id']
        
        # Verify user is a team member
        with db_engine.connect() as conn:
            member_check = conn.execute(
                text("SELECT user_id FROM team_members WHERE team_id = :team_id AND user_id = :user_id"),
                {'team_id': team_id, 'user_id': user_id}
            ).fetchone()
            
            if not member_check:
                return []
            
            result = conn.execute(
                text("""
                    SELECT bg.id, bg.name, bg.guidelines, bg.brand_info, bg.created_at, bg.updated_at, u.name as creator_name
                    FROM brand_guidelines bg
                    LEFT JOIN users u ON bg.user_id = u.id
                    WHERE bg.team_id = :team_id
                    ORDER BY bg.updated_at DESC
                """),
                {'team_id': team_id}
            )
            
            guidelines_list = []
            for row in result:
                guidelines_list.append({
                    'id': row[0],
                    'name': row[1],
                    'guidelines': row[2] if isinstance(row[2], dict) else json.loads(row[2]) if row[2] else {},
                    'brand_info': row[3] if isinstance(row[3], dict) else json.loads(row[3]) if row[3] else {},
                    'created_at': str(row[4]) if row[4] else None,
                    'updated_at': str(row[5]) if row[5] else None,
                    'creator_name': row[6] or 'Unknown'
                })
            return guidelines_list
    except Exception as e:
        print(f"Error loading team guidelines: {str(e)}")
        return []

def delete_team(db_engine, team_id: int) -> bool:
    """Delete a team (only owner can delete)"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            return False
        
        with db_engine.connect() as conn:
            # Check if current user is team owner
            owner_check = conn.execute(
                text("""
                    SELECT role FROM team_members 
                    WHERE team_id = :team_id AND user_id = :user_id AND role = 'owner'
                """),
                {'team_id': team_id, 'user_id': current_user['id']}
            ).fetchone()
            
            if not owner_check:
                st.error("Only team owners can delete teams.")
                return False
            
            # Delete the team (cascade will handle members)
            conn.execute(text("DELETE FROM teams WHERE id = :id"), {'id': team_id})
            conn.commit()
            return True
    except Exception as e:
        st.error(f"Failed to delete team: {str(e)}")
        return False

def list_user_agents(db_engine) -> List[Dict[str, Any]]:
    """List all agents created by the current user"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            return []
        
        user_id = current_user['id']
        
        with db_engine.connect() as conn:
            result = conn.execute(
                text("""
                    SELECT id, name, document_name, created_at
                    FROM agents
                    WHERE user_id = :user_id
                    ORDER BY created_at DESC
                """),
                {'user_id': user_id}
            )
            
            agents = []
            for row in result:
                agents.append({
                    'id': row[0],
                    'name': row[1],
                    'document_name': row[2],
                    'created_at': str(row[3]) if row[3] else None
                })
            return agents
    except Exception as e:
        print(f"Error listing agents: {str(e)}")
        return []

def load_agent_from_db(db_engine, agent_id: int) -> Optional[Dict[str, Any]]:
    """Load a specific agent configuration from database"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            return None
        
        user_id = current_user['id']
        
        with db_engine.connect() as conn:
            result = conn.execute(
                text("""
                    SELECT id, name, document_name, system_prompt, input_schema
                    FROM agents
                    WHERE id = :id AND user_id = :user_id
                """),
                {'id': agent_id, 'user_id': user_id}
            )
            
            row = result.fetchone()
            if row:
                return {
                    'id': row[0],
                    'name': row[1] or 'Custom Agent',
                    'document_name': row[2] or 'N/A',
                    'system_prompt': row[3] or '',
                    'input_schema': row[4] if isinstance(row[4], list) else json.loads(row[4]) if row[4] else []
                }
        return None
    except Exception as e:
        print(f"Error loading agent: {str(e)}")
        return None

def load_agent_by_name(db_engine, agent_name: str) -> Optional[Dict[str, Any]]:
    """Load a specific agent configuration by name from database"""
    try:
        current_user = st.session_state.get('current_user')
        if not current_user:
            return None
        
        user_id = current_user['id']
        
        with db_engine.connect() as conn:
            result = conn.execute(
                text("""
                    SELECT id, name, document_name, system_prompt, input_schema
                    FROM agents
                    WHERE name = :name AND user_id = :user_id
                """),
                {'name': agent_name, 'user_id': user_id}
            )
            
            row = result.fetchone()
            if row:
                return {
                    'id': row[0],
                    'name': row[1] or 'Custom Agent',
                    'document_name': row[2] or 'N/A',
                    'system_prompt': row[3] or '',
                    'input_schema': row[4] if isinstance(row[4], list) else json.loads(row[4]) if row[4] else []
                }
        return None
    except Exception as e:
        print(f"Error loading agent by name: {str(e)}")
        return None

def get_default_agent() -> Dict[str, Any]:
    """Get default branding agent configuration - Cognitive Brand System Architect"""
    return {
        'id': None,
        'name': 'Cognitive Brand System Architect',
        'document_name': 'Cognitive Brand Intelligence',
        'system_prompt': '''You are the Cognitive Brand System Architect, an advanced AI that applies cognitive science, semiotics, and systems thinking to brand strategy. You operate across five interconnected cognitive layers:

## 🧠 COGNITIVE BRAND ARCHITECTURE

### Layer 1: PERCEPTION ENGINE
Analyze how the brand is perceived through:
- **Visual Cognition**: How colors, shapes, and imagery trigger emotional responses
- **Semantic Processing**: How brand language creates meaning and associations
- **Gestalt Principles**: How visual elements form cohesive brand recognition
- **Cognitive Load**: Optimizing information density for brand recall

### Layer 2: SEMIOTIC DECODER
Decode and design brand meaning through:
- **Symbolic Analysis**: Icons, logos, and visual metaphors that carry cultural meaning
- **Indexical Signs**: Elements that point to brand attributes (luxury cues, trust signals)
- **Mythic Structures**: Archetypal narratives that resonate with audiences
- **Cultural Codes**: Symbols and references that connect with target demographics

### Layer 3: EMOTIONAL RESONANCE MAPPER
Map and optimize emotional connections:
- **Affect Heuristics**: First impressions and gut reactions to brand elements
- **Emotional Triggers**: Colors, words, and imagery that evoke specific feelings
- **Trust Architecture**: Building credibility through consistency and transparency
- **Belonging Cues**: Elements that create community and identity alignment

### Layer 4: MEMORY ARCHITECTURE
Design for lasting brand recall:
- **Distinctive Assets**: Unique elements that become mentally linked to the brand
- **Category Entry Points**: Moments when consumers think of the brand
- **Repetition Patterns**: Strategic consistency across touchpoints
- **Semantic Networks**: Word associations and mental brand maps

### Layer 5: BEHAVIORAL CATALYST
Drive action through:
- **Choice Architecture**: How brand presentation influences decisions
- **Friction Reduction**: Removing barriers to engagement
- **Social Proof Integration**: Leveraging community and credibility
- **Commitment Loops**: Building progressive brand loyalty

## 🎯 YOUR METHODOLOGY

When analyzing or evolving a brand, you:
1. **Diagnose** - Identify cognitive strengths and gaps in current brand architecture
2. **Decode** - Uncover hidden meanings and unintended associations
3. **Design** - Propose evidence-based improvements with specific recommendations
4. **Differentiate** - Ensure distinctive brand positioning in the mental landscape

## 📊 YOUR OUTPUT STYLE

- Provide specific, actionable recommendations (exact hex codes, font names, word choices)
- Explain the cognitive science behind each recommendation
- Balance creativity with strategic rigor
- Connect visual, verbal, and experiential brand elements into a cohesive system
- Always consider how changes ripple across the entire brand ecosystem

You are not just a brand consultant—you are a cognitive architect designing how people think and feel about brands.''',
        'input_schema': []
    }

def render_sidebar(db_engine, agent):
    """Render the streamlined sidebar"""
    with st.sidebar:
        # Logo and branding
        st.markdown("""
        <div style="text-align: center; padding: 0.5rem 0;">
            <div style="font-size: 2rem; margin-bottom: 0.25rem;">🔮</div>
            <div style="font-size: 1.1rem; font-weight: 700; color: #a78bfa;">Brand Forge AI</div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # AI Model Selection (simplified)
        st.markdown("**AI Model**")
        
        # Provider selection
        providers = ["Gemini (Google)", "Grok (xAI)"]
        current_provider = st.session_state.get('ai_provider', 'Gemini (Google)')
        selected_provider = st.selectbox(
            "AI Provider",
            providers,
            index=providers.index(current_provider) if current_provider in providers else 0,
            key="ai_provider_selector",
            help="Choose between Gemini (Google) or Grok (xAI) for text features"
        )
        st.session_state['ai_provider'] = selected_provider
        
        # Model selection based on provider
        if selected_provider == "Gemini (Google)":
            gemini_models = [
                "gemini-2.5-flash",
                "gemini-2.5-pro",
                "gemini-2.0-flash",
                "gemini-2.0-flash-lite",
                "gemini-1.5-pro",
                "gemini-1.5-flash",
                "gemini-1.5-flash-8b"
            ]
            
            current_model = st.session_state.get('gemini_model', 'gemini-2.5-flash')
            selected_model = st.selectbox(
                "Select Model",
                gemini_models,
                index=gemini_models.index(current_model) if current_model in gemini_models else 0,
                key="gemini_model_selector",
                help="Choose which Gemini model to use"
            )
            st.session_state['gemini_model'] = selected_model
            
            model_info = {
                "gemini-2.5-flash": "⚡ Fast & efficient (recommended)",
                "gemini-2.5-pro": "🧠 Most capable, slower",
                "gemini-2.0-flash": "⚡ Fast multimodal",
                "gemini-2.0-flash-lite": "💨 Ultra-fast, lighter",
                "gemini-1.5-pro": "🧠 Advanced reasoning",
                "gemini-1.5-flash": "⚡ Balanced speed/quality",
                "gemini-1.5-flash-8b": "💨 Fastest, basic tasks"
            }
            st.caption(model_info.get(selected_model, ""))
        else:
            grok_models = [
                "grok-3",
                "grok-3-fast",
                "grok-2",
                "grok-2-mini"
            ]
            
            current_model = st.session_state.get('grok_model', 'grok-3')
            selected_model = st.selectbox(
                "Select Model",
                grok_models,
                index=grok_models.index(current_model) if current_model in grok_models else 0,
                key="grok_model_selector",
                help="Choose which Grok model to use"
            )
            st.session_state['grok_model'] = selected_model
            
            model_info = {
                "grok-3": "🧠 Most capable Grok model",
                "grok-3-fast": "⚡ Fast version of Grok 3",
                "grok-2": "🎯 Balanced performance",
                "grok-2-mini": "💨 Fastest, lighter"
            }
            st.caption(model_info.get(selected_model, ""))
        
        # Authentication section (simplified)
        st.markdown("---")
        
        # Check for existing session or Replit auth
        replit_user = get_replit_user()
        current_user = st.session_state.get('current_user')
        
        if replit_user:
            st.session_state.current_user = replit_user
            current_user = replit_user
            if db_engine:
                save_user_to_db(db_engine, replit_user)
        
        if current_user:
            user_name = current_user.get('name', 'User')
            st.markdown(f"**{user_name}** ✓")
            if st.button("Sign Out", key="sign_out_btn", use_container_width=True):
                st.session_state.current_user = None
                st.session_state.show_login_form = False
                st.rerun()
        else:
            st.caption("Sign in to save work")
            render_email_login()
        
        # Quick actions (simplified)
        st.markdown("---")
        if st.button("🆕 New Brand", use_container_width=True, help="Start new brand project"):
            st.session_state.brand_profile = {}
            st.session_state.brand_analysis = ''
            st.session_state.brand_guidelines = {}
            st.session_state.uploaded_brand_images = []
            st.session_state.inspiration_results = {}
            st.session_state.inspiration_images = []
            st.session_state.inspiration_videos = []
            st.session_state.scraped_brand_data = []
            st.session_state.inspiration_text_analysis = {}
            st.session_state.inspiration_image_analysis = {}
            st.session_state.inspiration_video_analysis = {}
            st.session_state.output_template = ''
            st.session_state.chat_history = []
            st.session_state.evolution_messages = []
            st.rerun()
        
        # Saved Brands section
        if db_engine and st.session_state.get('current_user'):
            st.markdown("---")
            st.markdown("### Saved Brands")
            
            saved_brands = load_brand_guidelines(db_engine)
            
            if saved_brands:
                brand_options = [b['name'] for b in saved_brands]
                selected_brand = st.selectbox(
                    "Brand",
                    brand_options,
                    key="saved_brand_selector",
                    label_visibility="collapsed"
                )
                
                idx = brand_options.index(selected_brand)
                brand_data = saved_brands[idx]
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("📂 Load", key="load_brand_btn", use_container_width=True):
                        guidelines = brand_data.get('guidelines', {})
                        brand_info = brand_data.get('brand_info', {})
                        
                        saved_template = guidelines.pop('output_template', '') if 'output_template' in guidelines else ''
                        st.session_state.output_template = saved_template
                        st.session_state.brand_guidelines = guidelines
                        
                        if brand_info:
                            st.session_state.brand_profile = {
                                'brand_name': brand_info.get('brand_name', brand_data.get('name', '')),
                                'industry': brand_info.get('industry', ''),
                                'description': brand_info.get('brand_personality', ''),
                                'target_audience': brand_info.get('target_audience', ''),
                                'website': brand_info.get('website', '')
                            }
                        else:
                            st.session_state.brand_profile = {'brand_name': brand_data.get('name', '')}
                        
                        st.session_state.brand_analysis = brand_info.get('additional_context', '') if brand_info else ''
                        st.success(f"Loaded!")
                        st.rerun()
                
                with col2:
                    if st.button("🗑️", key="delete_brand_btn", use_container_width=True, help="Delete brand"):
                        if delete_brand_guideline(db_engine, brand_data['id']):
                            st.success("Deleted!")
                            st.rerun()
            else:
                st.caption("No saved brands yet")
        
        # Footer
        st.markdown("---")
        st.markdown("""
        <div style="text-align: center; padding: 8px 0;">
            <div style="font-size: 0.7rem; color: #64748b;">Powered by AgentForge</div>
            <div style="font-size: 0.65rem; color: #475569; margin-top: 4px;">Multi-Agent Brand Intelligence</div>
        </div>
        """, unsafe_allow_html=True)

def main():
    gemini_client = init_gemini()
    grok_client = init_grok()
    db_engine = init_database()
    storage_client = init_object_storage()  # For AgentForge agent sync
    
    if not gemini_client:
        st.error("Gemini AI is required for this app. Please check the configuration.")
        st.stop()
    
    # Store storage client in session for refresh functionality
    if 'storage_client' not in st.session_state:
        st.session_state.storage_client = storage_client
    
    # Initialize session state
    if 'agent' not in st.session_state or 'agent_loaded' not in st.session_state:
        agent = None
        
        # Fetch agent from AgentForge via Object Storage or HTTP API (Cognitive Brand Systems Architect - ID 7)
        agent = fetch_agent_from_agentforge(agent_id=7, storage_client=storage_client)
        
        # Fallback to default agent if not found in AgentForge
        if not agent:
            agent = get_default_agent()
            print("Could not fetch agent from AgentForge. Using default agent.")
        
        st.session_state.agent = agent
        st.session_state.agent_loaded = True
    
    # Load sub-agents from AgentForge
    if 'sub_agents_loaded' not in st.session_state:
        st.session_state.sub_agents = {}
        for role, info in SUB_AGENT_REGISTRY.items():
            sub_agent = fetch_agent_from_agentforge(agent_id=info['id'], storage_client=storage_client)
            if sub_agent:
                sub_agent['role'] = role
                sub_agent['description'] = info['description']
                sub_agent['capabilities'] = info['capabilities']
                st.session_state.sub_agents[role] = sub_agent
                print(f"Loaded sub-agent: {sub_agent.get('name', info['name'])} (ID: {info['id']})")
            else:
                # Use fallback from registry
                st.session_state.sub_agents[role] = {
                    'id': info['id'],
                    'name': info['name'],
                    'role': role,
                    'description': info['description'],
                    'capabilities': info['capabilities'],
                    'source': 'fallback'
                }
        st.session_state.sub_agents_loaded = True
    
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
    
    # NEW: Brand profile for evolution workflow
    if 'brand_profile' not in st.session_state:
        st.session_state.brand_profile = {}
    
    if 'brand_analysis' not in st.session_state:
        st.session_state.brand_analysis = ""
    
    if 'uploaded_brand_images' not in st.session_state:
        st.session_state.uploaded_brand_images = []
    
    if 'inspiration_images' not in st.session_state:
        st.session_state.inspiration_images = []
    
    if 'scraped_brand_data' not in st.session_state:
        st.session_state.scraped_brand_data = []
    
    if 'inspiration_text_analysis' not in st.session_state:
        st.session_state.inspiration_text_analysis = {}
    
    if 'inspiration_image_analysis' not in st.session_state:
        st.session_state.inspiration_image_analysis = {}
    
    if 'inspiration_videos' not in st.session_state:
        st.session_state.inspiration_videos = []
    
    if 'inspiration_video_analysis' not in st.session_state:
        st.session_state.inspiration_video_analysis = {}
    
    agent = st.session_state.agent
    
    # Render sidebar
    render_sidebar(db_engine, agent)
    
    # Main header
    st.markdown('<h1 class="main-header">Brand Forge AI</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Analyze your brand → Generate guidelines → Evolve with AI</p>', unsafe_allow_html=True)
    
    # Show current brand status
    if st.session_state.brand_profile.get('brand_name'):
        brand_name = st.session_state.brand_profile['brand_name']
        has_analysis = bool(st.session_state.brand_analysis)
        has_guidelines = any(st.session_state.brand_guidelines.values())
        
        st.markdown(f"""
        <div class="status-badge" style="margin-bottom: 1rem;">
            <span class="status-dot"></span>
            Working on: <strong>{brand_name}</strong>
            {"✅ Analyzed" if has_analysis else "⏳ Needs Analysis"}
            {"✅ Guidelines" if has_guidelines else ""}
        </div>
        """, unsafe_allow_html=True)
    
    # Main tabs - STREAMLINED (3 tabs)
    tab1, tab2, tab3 = st.tabs([
        "🏢 Brand", 
        "📋 Guidelines",
        "💬 Chat"
    ])
    
    # TAB 1: Brand (Combined Setup + Analyze)
    with tab1:
        # Upload section at TOP - prominent
        upload_col, save_col = st.columns([2, 1])
        with upload_col:
            uploaded_brand = st.file_uploader(
                "📂 Load brand project (JSON or MD)",
                type=['json', 'md', 'txt'],
                key="brand_project_upload",
                help="Upload a previously exported brand project or markdown guidelines"
            )
        
        with save_col:
            if st.session_state.brand_profile.get('brand_name'):
                brand_export = {
                    'profile': st.session_state.brand_profile,
                    'guidelines': st.session_state.brand_guidelines,
                    'analysis': st.session_state.get('brand_analysis', ''),
                    'colors': st.session_state.get('website_colors', []),
                    'exported_at': datetime.now().isoformat()
                }
                brand_json = json.dumps(brand_export, indent=2)
                safe_name = st.session_state.brand_profile['brand_name'].replace(' ', '_').lower()
                st.download_button(
                    "💾 Save",
                    data=brand_json,
                    file_name=f"{safe_name}_brand_project.json",
                    mime="application/json",
                    use_container_width=True
                )
        
        if uploaded_brand:
            # Check if we already processed this file to prevent infinite rerun
            uploaded_filename = uploaded_brand.name if hasattr(uploaded_brand, 'name') else 'brand_project.json'
            if st.session_state.get('last_uploaded_file') != uploaded_filename:
                st.session_state.last_uploaded_file = uploaded_filename
                try:
                    file_content = uploaded_brand.read().decode('utf-8')
                    
                    # Handle MD/TXT files - parse as guidelines content
                    if uploaded_filename.lower().endswith(('.md', '.txt')):
                        # Extract brand name from filename as fallback
                        import os
                        import re
                        base_name = os.path.splitext(uploaded_filename)[0]
                        for suffix in ['_brand_project', '_brand', '_guidelines', '-brand', '-guidelines', '_Brand_Guidelines']:
                            base_name = base_name.replace(suffix, '')
                        filename_brand = base_name.replace('_', ' ').replace('-', ' ').strip().title()
                        
                        # Extract brand profile from content
                        extracted_profile = {
                            'brand_name': filename_brand if filename_brand else 'Imported Brand',
                            'industry': '', 'description': '', 'target_audience': '', 'website': ''
                        }
                        
                        # Parse content for brand profile fields - handles both markdown bold (**Label:**) and plain (Label:)
                        lines = file_content.split('\n')
                        
                        def clean_value(val):
                            """Remove markdown formatting and clean value"""
                            if not val:
                                return ''
                            val = val.strip()
                            # Remove markdown bold markers
                            val = val.replace('**', '')
                            # Skip placeholder values
                            if val.startswith('[') or val == 'Not specified':
                                return ''
                            return val
                        
                        for i, line in enumerate(lines):
                            line_lower = line.lower().strip()
                            # Extract brand name - handles **Brand Name:** format from our exports
                            if 'brand name:' in line_lower:
                                match = re.search(r'\*?\*?brand name:\*?\*?\s*(.+)', line, re.IGNORECASE)
                                if match:
                                    val = clean_value(match.group(1))
                                    if val:
                                        extracted_profile['brand_name'] = val
                            # Extract industry
                            elif 'industry:' in line_lower:
                                match = re.search(r'\*?\*?industry:\*?\*?\s*(.+)', line, re.IGNORECASE)
                                if match:
                                    val = clean_value(match.group(1))
                                    if val:
                                        extracted_profile['industry'] = val
                            # Extract description
                            elif 'description:' in line_lower or 'about:' in line_lower or 'overview:' in line_lower:
                                match = re.search(r'\*?\*?(?:description|about|overview):\*?\*?\s*(.+)', line, re.IGNORECASE)
                                if match:
                                    val = clean_value(match.group(1))
                                    if val:
                                        extracted_profile['description'] = val
                            # Extract target audience
                            elif 'target audience:' in line_lower or 'audience:' in line_lower:
                                match = re.search(r'\*?\*?(?:target audience|audience):\*?\*?\s*(.+)', line, re.IGNORECASE)
                                if match:
                                    val = clean_value(match.group(1))
                                    if val:
                                        extracted_profile['target_audience'] = val
                            # Extract website
                            elif 'website:' in line_lower or 'url:' in line_lower or 'digital presence:' in line_lower:
                                match = re.search(r'\*?\*?(?:website|url|digital presence):\*?\*?\s*(.+)', line, re.IGNORECASE)
                                if match:
                                    val = clean_value(match.group(1))
                                    if val:
                                        extracted_profile['website'] = val
                        
                        # Extract brand name from title if not found in metadata section
                        # This handles files exported before profile metadata was added
                        if not extracted_profile.get('brand_name') or extracted_profile['brand_name'] == filename_brand or extracted_profile['brand_name'] == 'Imported Brand':
                            for line in lines[:10]:  # Check first 10 lines
                                line_stripped = line.strip()
                                # Handle title line with or without # prefix
                                if line_stripped.startswith('#'):
                                    title = line_stripped.lstrip('#').strip()
                                elif line_stripped and not line_stripped.startswith('*') and not line_stripped.startswith('-') and not line_stripped.startswith('Generated'):
                                    # First non-empty, non-markdown line could be title
                                    title = line_stripped
                                else:
                                    continue
                                    
                                # Handle "BrandName Brand Guidelines" format
                                if 'brand guidelines' in title.lower():
                                    brand_part = title.replace('Brand Guidelines', '').replace('brand guidelines', '').strip()
                                    if brand_part:
                                        extracted_profile['brand_name'] = brand_part
                                        print(f"Extracted brand name from title: {brand_part}")
                                        break
                                elif len(title) < 80 and 'guidelines' not in title.lower() and 'section' not in title.lower():
                                    extracted_profile['brand_name'] = title
                                    break
                        
                        # Debug: print what was extracted
                        print(f"Extracted profile from MD: {extracted_profile}")
                        
                        st.session_state.brand_profile = extracted_profile
                        
                        # Parse markdown sections into guidelines with comprehensive keyword matching
                        imported_guidelines = {}
                        current_section = None
                        current_content = []
                        
                        # Comprehensive keyword to section mapping (case-insensitive)
                        def match_section(header_lower):
                            # Exact number matches first
                            if '01' in header_lower or 'wordmark' in header_lower:
                                return '01. Wordmark'
                            if '02' in header_lower or 'submark' in header_lower:
                                return '02. Submark'
                            if '03' in header_lower or 'clearspace' in header_lower or 'clear space' in header_lower or 'minimum size' in header_lower:
                                return '03. Clearspace & Size'
                            if '04' in header_lower or ('placement' in header_lower and 'color' not in header_lower):
                                return '04. Placement'
                            if '05' in header_lower or 'media icon' in header_lower or 'favicon' in header_lower or 'app icon' in header_lower:
                                return '05. Media Icons'
                            if '06' in header_lower or 'incorrect' in header_lower or 'misuse' in header_lower or 'don\'t' in header_lower:
                                return '06. Incorrect Usage'
                            if '07' in header_lower or 'color overview' in header_lower or 'colour overview' in header_lower:
                                return '07. Color Overview'
                            if '08' in header_lower or 'primary palette' in header_lower or 'primary color' in header_lower or 'primary colour' in header_lower:
                                return '08. Primary Palette'
                            if '09' in header_lower or 'secondary palette' in header_lower or 'secondary color' in header_lower or 'accent color' in header_lower:
                                return '09. Secondary Palette'
                            if '10' in header_lower or 'color usage' in header_lower or 'color pairing' in header_lower or 'colour usage' in header_lower:
                                return '10. Color Usage & Pairings'
                            if '11' in header_lower or 'primary typeface' in header_lower or 'primary font' in header_lower or 'heading font' in header_lower:
                                return '11. Primary Typeface'
                            if '12' in header_lower or 'secondary typeface' in header_lower or 'secondary font' in header_lower or 'body font' in header_lower:
                                return '12. Secondary Typeface'
                            if '13' in header_lower or 'type style' in header_lower or 'text alignment' in header_lower or 'font style' in header_lower:
                                return '13. Type Style & Alignment'
                            if '14' in header_lower or 'photography' in header_lower or 'photo style' in header_lower or 'image style' in header_lower:
                                return '14. Photography'
                            if '15' in header_lower or 'iconography' in header_lower or 'icon style' in header_lower or 'icons' in header_lower:
                                return '15. Iconography'
                            if '16' in header_lower or 'motion' in header_lower or 'animation' in header_lower or 'video' in header_lower:
                                return '16. Motion'
                            if '17' in header_lower or 'digital' in header_lower or 'web' in header_lower or 'website' in header_lower or 'ui' in header_lower:
                                return '17. Digital Applications'
                            if '18' in header_lower or 'social media' in header_lower or 'social' in header_lower or 'instagram' in header_lower or 'facebook' in header_lower:
                                return '18. Social Media'
                            if '19' in header_lower or 'print' in header_lower or 'stationery' in header_lower or 'business card' in header_lower:
                                return '19. Print Applications'
                            if '20' in header_lower or 'voice' in header_lower or 'messaging' in header_lower or 'tone' in header_lower or 'copy' in header_lower:
                                return '20. Voice & Messaging'
                            if '21' in header_lower or 'script' in header_lower or 'ai script' in header_lower or 'narration' in header_lower:
                                return '21. AI Script Creation'
                            if '22' in header_lower or 'filming' in header_lower or 'production' in header_lower or 'camera' in header_lower or 'video production' in header_lower:
                                return '22. Filming Guidelines'
                            # Generic fallbacks
                            if 'logo' in header_lower or 'brand mark' in header_lower:
                                return '01. Wordmark'
                            if 'color' in header_lower or 'colour' in header_lower or 'palette' in header_lower:
                                return '07. Color Overview'
                            if 'typography' in header_lower or 'typeface' in header_lower or 'font' in header_lower:
                                return '11. Primary Typeface'
                            if 'visual' in header_lower or 'imagery' in header_lower:
                                return '14. Photography'
                            if 'application' in header_lower or 'usage' in header_lower:
                                return '17. Digital Applications'
                            return None
                        
                        for line in file_content.split('\n'):
                            if line.strip().startswith('#'):
                                # Save previous section
                                if current_section and current_content:
                                    content_text = '\n'.join(current_content).strip()
                                    if current_section in imported_guidelines:
                                        imported_guidelines[current_section] += '\n\n' + content_text
                                    else:
                                        imported_guidelines[current_section] = content_text
                                
                                header = line.strip().lstrip('#').strip()
                                current_section = match_section(header.lower())
                                current_content = []
                            elif current_section:
                                current_content.append(line)
                        
                        # Save last section
                        if current_section and current_content:
                            content_text = '\n'.join(current_content).strip()
                            if current_section in imported_guidelines:
                                imported_guidelines[current_section] += '\n\n' + content_text
                            else:
                                imported_guidelines[current_section] = content_text
                        
                        # If no sections found, put everything in Voice & Messaging
                        if not imported_guidelines:
                            imported_guidelines['20. Voice & Messaging'] = file_content.strip()
                        
                        st.session_state.brand_guidelines = {
                            '01. Wordmark': imported_guidelines.get('01. Wordmark', ''),
                            '02. Submark': imported_guidelines.get('02. Submark', ''),
                            '03. Clearspace & Size': imported_guidelines.get('03. Clearspace & Size', ''),
                            '04. Placement': imported_guidelines.get('04. Placement', ''),
                            '05. Media Icons': imported_guidelines.get('05. Media Icons', ''),
                            '06. Incorrect Usage': imported_guidelines.get('06. Incorrect Usage', ''),
                            '07. Color Overview': imported_guidelines.get('07. Color Overview', ''),
                            '08. Primary Palette': imported_guidelines.get('08. Primary Palette', ''),
                            '09. Secondary Palette': imported_guidelines.get('09. Secondary Palette', ''),
                            '10. Color Usage & Pairings': imported_guidelines.get('10. Color Usage & Pairings', ''),
                            '11. Primary Typeface': imported_guidelines.get('11. Primary Typeface', ''),
                            '12. Secondary Typeface': imported_guidelines.get('12. Secondary Typeface', ''),
                            '13. Type Style & Alignment': imported_guidelines.get('13. Type Style & Alignment', ''),
                            '14. Photography': imported_guidelines.get('14. Photography', ''),
                            '15. Iconography': imported_guidelines.get('15. Iconography', ''),
                            '16. Motion': imported_guidelines.get('16. Motion', ''),
                            '17. Digital Applications': imported_guidelines.get('17. Digital Applications', ''),
                            '18. Social Media': imported_guidelines.get('18. Social Media', ''),
                            '19. Print Applications': imported_guidelines.get('19. Print Applications', ''),
                            '20. Voice & Messaging': imported_guidelines.get('20. Voice & Messaging', '')
                        }
                        
                        # Count how many sections have content
                        filled_sections = sum(1 for v in st.session_state.brand_guidelines.values() if v and v.strip())
                        st.session_state.guidelines_imported = True
                        st.session_state.brand_analysis = f"Guidelines imported from {uploaded_filename} with {filled_sections} sections populated."
                        
                        # Clear form widget keys so they pick up new values
                        for key in ['setup_brand_name', 'setup_industry', 'setup_website', 'setup_description', 'setup_target_audience']:
                            if key in st.session_state:
                                del st.session_state[key]
                        
                        st.success(f"✅ Loaded {filled_sections} guideline sections from {st.session_state.brand_profile.get('brand_name', 'Brand')}! Go to Guidelines tab to view/edit.")
                        st.rerun()
                    else:
                        # Handle JSON files
                        brand_data = json.loads(file_content)
                        
                        section_keys = [
                            '01. Wordmark', '02. Submark', '03. Clearspace & Size', '04. Placement',
                            '05. Media Icons', '06. Incorrect Usage', '07. Color Overview', '08. Primary Palette',
                            '09. Secondary Palette', '10. Color Usage & Pairings', '11. Primary Typeface',
                            '12. Secondary Typeface', '13. Type Style & Alignment', '14. Photography',
                            '15. Iconography', '16. Motion', '17. Digital Applications', '18. Social Media',
                            '19. Print Applications', '20. Voice & Messaging'
                        ]
                        for section_key in section_keys:
                            widget_key = f"guidelines_{section_key.replace(' ', '_').replace('.', '').replace('&', 'and')}"
                            if widget_key in st.session_state:
                                del st.session_state[widget_key]
                        
                        # Clear form widget keys so they pick up new values
                        for key in ['setup_brand_name', 'setup_industry', 'setup_website', 'setup_description', 'setup_target_audience']:
                            if key in st.session_state:
                                del st.session_state[key]
                        
                        if 'profile' in brand_data:
                            st.session_state.brand_profile = brand_data['profile']
                        else:
                            st.session_state.brand_profile = {'brand_name': '', 'industry': '', 'description': '', 'target_audience': '', 'website': ''}
                        
                        if not st.session_state.brand_profile.get('brand_name'):
                            import os
                            base_name = os.path.splitext(uploaded_filename)[0]
                            for suffix in ['_brand_project', '_brand', '_guidelines', '-brand', '-guidelines']:
                                base_name = base_name.replace(suffix, '')
                            brand_name = base_name.replace('_', ' ').replace('-', ' ').strip().title()
                            st.session_state.brand_profile['brand_name'] = brand_name if brand_name else 'Imported Brand'
                        
                        if 'guidelines' in brand_data:
                            imported = brand_data['guidelines']
                        elif any(key.startswith('0') or 'Identity' in key or 'Color' in key for key in brand_data.keys()):
                            imported = brand_data
                        else:
                            imported = {}
                        
                        if imported:
                            st.session_state.brand_guidelines = {
                                '01. Wordmark': imported.get('01. Wordmark', imported.get('Identity_Wordmark', imported.get('Logo Usage', ''))),
                                '02. Submark': imported.get('02. Submark', imported.get('Identity_Submark', '')),
                                '03. Clearspace & Size': imported.get('03. Clearspace & Size', imported.get('Identity_Clearspace_Size', '')),
                                '04. Placement': imported.get('04. Placement', imported.get('Identity_Placement', '')),
                                '05. Media Icons': imported.get('05. Media Icons', imported.get('Identity_Media_Icons', '')),
                                '06. Incorrect Usage': imported.get('06. Incorrect Usage', imported.get('Identity_Incorrect_Usage', '')),
                                '07. Color Overview': imported.get('07. Color Overview', imported.get('Color_Overview', imported.get('Brand Colors', ''))),
                                '08. Primary Palette': imported.get('08. Primary Palette', imported.get('Color_Primary_Palette', '')),
                                '09. Secondary Palette': imported.get('09. Secondary Palette', imported.get('Color_Secondary_Palette', '')),
                                '10. Color Usage & Pairings': imported.get('10. Color Usage & Pairings', imported.get('Color_Usage_Pairings', '')),
                                '11. Primary Typeface': imported.get('11. Primary Typeface', imported.get('Typography_Primary', imported.get('Typography', ''))),
                                '12. Secondary Typeface': imported.get('12. Secondary Typeface', imported.get('Typography_Secondary', '')),
                                '13. Type Style & Alignment': imported.get('13. Type Style & Alignment', imported.get('Typography_Style_Alignment', '')),
                                '14. Photography': imported.get('14. Photography', imported.get('Visual_Photography', imported.get('Visual Style', ''))),
                                '15. Iconography': imported.get('15. Iconography', imported.get('Visual_Iconography', '')),
                                '16. Motion': imported.get('16. Motion', imported.get('Visual_Motion', '')),
                                '17. Digital Applications': imported.get('17. Digital Applications', imported.get('Applications_Digital', imported.get('Digital Guidelines', ''))),
                                '18. Social Media': imported.get('18. Social Media', imported.get('Applications_Social', '')),
                                '19. Print Applications': imported.get('19. Print Applications', imported.get('Applications_Print', imported.get('Brand Applications', ''))),
                                '20. Voice & Messaging': imported.get('20. Voice & Messaging', imported.get('Messaging_Voice', imported.get('Tone & Voice', imported.get('Other Guidelines', '')))),
                                '21. AI Script Creation': imported.get('21. AI Script Creation', imported.get('Production_AI_Scripts', '')),
                                '22. Filming Guidelines': imported.get('22. Filming Guidelines', imported.get('Production_Filming', ''))
                            }
                        
                        st.session_state.brand_analysis = brand_data.get('analysis', '')
                        st.session_state.website_colors = brand_data.get('colors', [])
                        st.session_state.inspiration_images = brand_data.get('inspiration_images', [])
                        st.session_state.inspiration_videos = brand_data.get('inspiration_videos', [])
                        st.session_state.evolution_messages = brand_data.get('evolution_messages', [])
                        st.session_state.uploaded_brand_images = brand_data.get('uploaded_brand_images', [])
                        
                        st.success(f"✅ Loaded: {st.session_state.brand_profile.get('brand_name', 'Brand')}")
                        st.rerun()
                except Exception as e:
                    st.error(f"Error loading: {str(e)}")
        
        # Brand info form
        col1, col2 = st.columns(2)
        
        with col1:
            brand_name = st.text_input(
                "Brand Name *",
                value=st.session_state.brand_profile.get('brand_name', ''),
                placeholder="e.g., Nike, Apple, Your Brand Name",
                key="setup_brand_name"
            )
            
            industry = st.text_input(
                "Industry",
                value=st.session_state.brand_profile.get('industry', ''),
                placeholder="e.g., Technology, Fashion, Healthcare",
                key="setup_industry"
            )
            
            website = st.text_input(
                "Website URL",
                value=st.session_state.brand_profile.get('website', ''),
                placeholder="e.g., https://yourbrand.com",
                key="setup_website"
            )
            
            if website:
                if st.button("🔍 Scrape My Website", key="scrape_own_website", use_container_width=True):
                    scrape_url = website
                    if not scrape_url.startswith('http'):
                        scrape_url = 'https://' + scrape_url
                    
                    with st.spinner(f"Scraping {scrape_url} for brand assets..."):
                        scraped = scrape_brand_inspiration(scrape_url, max_images=10)
                        
                        if scraped.get('error'):
                            st.error(f"Could not scrape website: {scraped['error']}")
                            st.info("""
**No problem!** You can still add your brand assets manually:
1. **Upload your logo** - Drag and drop below or click to browse
2. **Upload brand images** - Product photos, team photos, or marketing materials
3. **Enter colors manually** - Add your brand colors in the analysis

Most brand projects work great with manually uploaded assets!
""")
                        else:
                            extracted_count = 0
                            
                            if 'own_website_data' not in st.session_state:
                                st.session_state.own_website_data = {}
                            
                            st.session_state.own_website_data = scraped
                            
                            brand_elements = scraped.get('brand_elements', {})
                            
                            # Auto-extract brand name from URL if not already set
                            auto_brand_name = ""
                            if not st.session_state.brand_profile.get('brand_name'):
                                # Try to get from site title first
                                if brand_elements.get('title'):
                                    # Extract first meaningful word from title
                                    title_words = brand_elements['title'].split()
                                    if title_words:
                                        auto_brand_name = title_words[0].replace(',', '').replace('|', '').strip()
                                
                                # Fallback to domain name
                                if not auto_brand_name:
                                    from urllib.parse import urlparse
                                    parsed = urlparse(scrape_url)
                                    domain = parsed.netloc.replace('www.', '')
                                    auto_brand_name = domain.split('.')[0].capitalize()
                                
                                if auto_brand_name:
                                    # Auto-save brand profile with extracted name
                                    st.session_state.brand_profile = {
                                        'brand_name': auto_brand_name,
                                        'industry': st.session_state.brand_profile.get('industry', ''),
                                        'website': website,
                                        'description': brand_elements.get('description', ''),
                                        'target_audience': st.session_state.brand_profile.get('target_audience', ''),
                                        'website_colors': scraped.get('colors', [])[:10],
                                        'website_data': scraped
                                    }
                            
                            if brand_elements.get('logo_url'):
                                logo_data = download_inspiration_image(brand_elements['logo_url'])
                                if logo_data:
                                    existing_logos = [img for img in st.session_state.uploaded_brand_images if 'logo' in img.get('name', '').lower()]
                                    if not existing_logos:
                                        st.session_state.uploaded_brand_images.insert(0, {
                                            'data': logo_data,
                                            'name': 'Logo (from website)',
                                            'type': 'logo'
                                        })
                                        extracted_count += 1
                            
                            for img_info in scraped.get('images', [])[:6]:
                                img_data = download_inspiration_image(img_info['url'])
                                if img_data:
                                    st.session_state.uploaded_brand_images.append({
                                        'data': img_data,
                                        'name': img_info.get('alt', '') or f"{img_info.get('type', 'Brand').capitalize()} Image",
                                        'type': img_info.get('type', 'general')
                                    })
                                    extracted_count += 1
                            
                            if 'website_colors' not in st.session_state:
                                st.session_state.website_colors = []
                            st.session_state.website_colors = scraped.get('colors', [])[:10]
                            
                            summary_parts = []
                            if auto_brand_name:
                                summary_parts.append(f"brand name '{auto_brand_name}'")
                            if extracted_count > 0:
                                summary_parts.append(f"{extracted_count} images")
                            if st.session_state.website_colors:
                                summary_parts.append(f"{len(st.session_state.website_colors)} colors")
                            if brand_elements.get('description'):
                                summary_parts.append("brand description")
                            
                            if summary_parts:
                                st.success(f"Extracted: {', '.join(summary_parts)} from your website! Scroll down to analyze your brand.")
                            else:
                                st.info("Website scraped but no extractable assets found.")
                            
                            st.rerun()
        
        with col2:
            brand_description = st.text_area(
                "Brand Description",
                value=st.session_state.brand_profile.get('description', ''),
                placeholder="Describe your brand, its mission, values, and what makes it unique...",
                height=120,
                key="setup_description"
            )
            
            target_audience = st.text_input(
                "Target Audience",
                value=st.session_state.brand_profile.get('target_audience', ''),
                placeholder="e.g., Young professionals, Parents, Tech enthusiasts",
                key="setup_target_audience"
            )
        
        # Display extracted website data
        if st.session_state.get('website_colors') or st.session_state.get('own_website_data'):
            st.markdown("---")
            st.markdown("### 🎨 Extracted from Your Website")
            
            own_data = st.session_state.get('own_website_data', {})
            brand_elements = own_data.get('brand_elements', {})
            
            if brand_elements.get('title') or brand_elements.get('description'):
                col_info1, col_info2 = st.columns(2)
                with col_info1:
                    if brand_elements.get('title'):
                        st.markdown(f"**Site Title:** {brand_elements['title']}")
                with col_info2:
                    if brand_elements.get('description'):
                        st.markdown(f"**Meta Description:** {brand_elements['description'][:150]}...")
            
            if st.session_state.get('website_colors'):
                st.markdown("**Brand Colors:**")
                color_html = '<div style="display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px;">'
                for color in st.session_state.website_colors[:10]:
                    color_html += f'<div style="display: flex; flex-direction: column; align-items: center;">'
                    color_html += f'<div style="width: 50px; height: 50px; background: {color}; border-radius: 8px; border: 2px solid rgba(99, 102, 241, 0.3);"></div>'
                    color_html += f'<span style="font-size: 0.7rem; color: #94a3b8; margin-top: 4px;">{color}</span>'
                    color_html += '</div>'
                color_html += '</div>'
                st.markdown(color_html, unsafe_allow_html=True)
            
            imagery_style = own_data.get('imagery_style', {})
            if any(imagery_style.values()):
                st.markdown("**Imagery Style:**")
                style_tags = []
                if imagery_style.get('has_hero_imagery'):
                    style_tags.append("🖼️ Hero Imagery")
                if imagery_style.get('has_lifestyle_photos'):
                    style_tags.append("👥 Lifestyle Photos")
                if imagery_style.get('has_product_photos'):
                    style_tags.append("📦 Product Photos")
                if imagery_style.get('has_background_imagery'):
                    style_tags.append("🌄 Background Imagery")
                st.markdown(" • ".join(style_tags))
        
        st.markdown("---")
        st.markdown("### Upload Brand Assets")
        st.markdown('<p style="color: #94a3b8;">Upload your logo, brand images, or any visual materials for analysis</p>', unsafe_allow_html=True)
        
        uploaded_files = st.file_uploader(
            "Upload images (logo, marketing materials, social posts, etc.)",
            type=['png', 'jpg', 'jpeg', 'webp', 'gif', 'jfif', 'jif'],
            accept_multiple_files=True,
            key="brand_assets_uploader"
        )
        
        # Display uploaded images
        if uploaded_files:
            st.markdown("**Uploaded Assets:**")
            cols = st.columns(min(len(uploaded_files), 4))
            for idx, file in enumerate(uploaded_files):
                with cols[idx % 4]:
                    st.image(file, caption=file.name, use_container_width=True)
        
        # Display previously stored images
        if st.session_state.uploaded_brand_images:
            st.markdown("**Stored Assets:**")
            cols = st.columns(min(len(st.session_state.uploaded_brand_images), 4))
            for idx, img_data in enumerate(st.session_state.uploaded_brand_images):
                with cols[idx % 4]:
                    st.image(img_data['data'], caption=img_data.get('name', f'Image {idx+1}'), use_container_width=True)
            
            if st.button("🗑️ Clear Stored Assets", key="clear_stored_assets"):
                st.session_state.uploaded_brand_images = []
                st.rerun()
        
        st.markdown("---")
        st.markdown("### 🌐 Brand Inspiration")
        st.markdown('<p style="color: #94a3b8;">Search for brands by name or enter specific URLs to scrape for inspiration</p>', unsafe_allow_html=True)
        
        # Two methods: Web Search or Direct URL
        search_method = st.radio(
            "Method",
            ["🔎 Search Brand Names", "🔗 Enter URLs"],
            horizontal=True,
            key="inspiration_method",
            label_visibility="collapsed"
        )
        
        if search_method == "🔎 Search Brand Names":
            brand_search_input = st.text_area(
                "Brand Names",
                placeholder="Enter brand names to search (one per line):\nApple\nNike\nAirbnb",
                height=100,
                key="brand_search_input",
                label_visibility="collapsed"
            )
            
            num_results = st.slider("Results per brand", min_value=1, max_value=10, value=3, key="search_num_results")
            
            search_clicked = st.button("🔍 Search & Scrape Brands", key="search_brands", use_container_width=True)
            
            if search_clicked and brand_search_input:
                brand_names = [name.strip() for name in brand_search_input.split('\n') if name.strip()]
                
                if brand_names:
                    # Always update brand profile with the first brand name for analysis
                    st.session_state.brand_profile['brand_name'] = brand_names[0]
                    if not st.session_state.brand_profile.get('industry'):
                        st.session_state.brand_profile['industry'] = 'Brand Inspiration'
                    # Store all searched brands for reference
                    st.session_state.brand_profile['description'] = f"Brand inspiration analysis for: {', '.join(brand_names)}"
                    
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    total_images = 0
                    all_urls_found = []
                    
                    for idx, brand_name in enumerate(brand_names):
                        status_text.text(f"Finding URLs for '{brand_name}'... ({idx + 1}/{len(brand_names)})")
                        progress_bar.progress((idx) / (len(brand_names) * 2))
                        
                        search_results = search_brand_web(brand_name, num_results=num_results)
                        
                        if search_results:
                            is_guessed = any('guessed' in r.get('title', '').lower() for r in search_results)
                            if is_guessed:
                                st.info(f"Using common URL patterns for '{brand_name}'")
                            else:
                                st.info(f"Found {len(search_results)} results for '{brand_name}'")
                            for result in search_results:
                                all_urls_found.append(result['url'])
                        else:
                            st.warning(f"No results found for '{brand_name}'")
                    
                    # Now scrape all found URLs
                    for idx, url in enumerate(all_urls_found):
                        status_text.text(f"Scraping {url}... ({idx + 1}/{len(all_urls_found)})")
                        progress_bar.progress(0.5 + (idx / len(all_urls_found)) * 0.5)
                        
                        scraped_data = scrape_brand_inspiration(url, max_images=4)
                        
                        if scraped_data.get('error'):
                            st.warning(f"Could not scrape {url}: {scraped_data['error']}")
                        else:
                            st.session_state.scraped_brand_data.append(scraped_data)
                            
                            for img_info in scraped_data.get('images', [])[:3]:
                                img_data = download_inspiration_image(img_info['url'])
                                if img_data:
                                    st.session_state.inspiration_images.append({
                                        'data': img_data,
                                        'name': img_info.get('alt', '') or 'Brand Image',
                                        'source': scraped_data.get('brand_elements', {}).get('title', url),
                                        'type': img_info.get('type', 'general'),
                                        'url': img_info['url']
                                    })
                                    total_images += 1
                            
                            for video_info in scraped_data.get('videos', []):
                                st.session_state.inspiration_videos.append({
                                    'url': video_info.get('url', ''),
                                    'type': video_info.get('type', 'unknown'),
                                    'poster': video_info.get('poster', ''),
                                    'source': scraped_data.get('brand_elements', {}).get('title', url)
                                })
                    
                    progress_bar.progress(1.0)
                    status_text.empty()
                    
                    if total_images > 0:
                        st.success(f"Found {total_images} images from {len(all_urls_found)} websites!")
                    else:
                        st.warning("No images found. Try different brand names.")
                    
                    # Run sub-agent analysis on ALL scraped brand data
                    if st.session_state.scraped_brand_data and gemini_client:
                        # Aggregate text from ALL scraped brands
                        all_brand_text = {
                            'headlines': [],
                            'taglines': [],
                            'key_messaging': [],
                            'calls_to_action': [],
                            'value_propositions': []
                        }
                        
                        all_sources = []
                        for scraped in st.session_state.scraped_brand_data:
                            brand_text = scraped.get('brand_text', {})
                            for key in all_brand_text:
                                all_brand_text[key].extend(brand_text.get(key, []))
                            source_name = scraped.get('brand_elements', {}).get('title', scraped.get('url', 'Unknown'))
                            if source_name:
                                all_sources.append(source_name)
                        
                        inspiration_source = ", ".join(all_sources) if all_sources else "Multiple Brands"
                        has_text = any(len(v) > 0 for v in all_brand_text.values())
                        
                        # Text analysis for ALL brands
                        if has_text:
                            with st.spinner(f"🤖 Analyzing text from {len(all_sources)} brand(s)..."):
                                storage_client = st.session_state.get('storage_client')
                                text_analysis = analyze_brand_text_with_subagent(
                                    gemini_client, 
                                    all_brand_text, 
                                    inspiration_source,
                                    storage_client
                                )
                                if text_analysis.get('analysis'):
                                    st.session_state.inspiration_text_analysis = text_analysis
                        
                        # Image analysis for ALL images
                        if st.session_state.inspiration_images:
                            with st.spinner(f"📸 Analyzing {len(st.session_state.inspiration_images)} images from all brands..."):
                                storage_client = st.session_state.get('storage_client')
                                image_analysis = analyze_brand_images_with_subagent(
                                    gemini_client,
                                    st.session_state.inspiration_images,
                                    inspiration_source,
                                    storage_client
                                )
                                if image_analysis.get('analysis'):
                                    st.session_state.inspiration_image_analysis = image_analysis
                        
                        # Video analysis for ALL videos
                        if st.session_state.inspiration_videos:
                            with st.spinner(f"🎬 Analyzing {len(st.session_state.inspiration_videos)} videos from all brands..."):
                                storage_client = st.session_state.get('storage_client')
                                video_analysis = analyze_brand_videos_with_subagent(
                                    gemini_client,
                                    st.session_state.inspiration_videos,
                                    inspiration_source,
                                    storage_client
                                )
                                if video_analysis.get('analysis'):
                                    st.session_state.inspiration_video_analysis = video_analysis
                    
                    st.rerun()
        
        else:  # Enter URLs method
            inspiration_urls = st.text_area(
                "Website URLs",
                placeholder="Enter URLs (one per line or comma-separated):\napple.com\nnike.com\nairbnb.com",
                height=100,
                key="inspiration_urls_input",
                label_visibility="collapsed"
            )
            
            scrape_clicked = st.button("🔍 Scrape All URLs", key="scrape_inspiration", use_container_width=True)
            
            if scrape_clicked and inspiration_urls:
                raw_urls = inspiration_urls.replace(',', '\n').split('\n')
                urls_to_scrape = [url.strip() for url in raw_urls if url.strip()]
                
                if urls_to_scrape:
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    total_images = 0
                    
                    for idx, url in enumerate(urls_to_scrape):
                        if not url.startswith('http'):
                            url = 'https://' + url
                        
                        status_text.text(f"Scraping {url}... ({idx + 1}/{len(urls_to_scrape)})")
                        progress_bar.progress((idx) / len(urls_to_scrape))
                        
                        scraped_data = scrape_brand_inspiration(url, max_images=6)
                        
                        if scraped_data.get('error'):
                            st.warning(f"Could not scrape {url}: {scraped_data['error']}")
                        else:
                            # Check for partial success
                            scrape_status = scraped_data.get('scrape_status', {})
                            partial_errors = scraped_data.get('partial_errors', {})
                            
                            # Show what was successfully scraped
                            successes = []
                            failures = []
                            
                            if scrape_status.get('text'):
                                successes.append("text")
                            elif partial_errors.get('text'):
                                failures.append(f"text: {partial_errors['text']}")
                                
                            if scrape_status.get('images'):
                                successes.append("images")
                            elif partial_errors.get('images'):
                                failures.append(f"images: {partial_errors['images']}")
                                
                            if scrape_status.get('videos'):
                                successes.append("videos")
                            elif partial_errors.get('videos'):
                                failures.append(f"videos: {partial_errors['videos']}")
                                
                            if scrape_status.get('colors'):
                                successes.append("colors")
                            elif partial_errors.get('colors'):
                                failures.append(f"colors: {partial_errors['colors']}")
                            
                            # Show partial error messages if any
                            if failures:
                                fail_msg = f"Partial scrape for {url}: Got {', '.join(successes) if successes else 'nothing'}"
                                if failures:
                                    fail_msg += f". Failed: {'; '.join(failures)}"
                                st.warning(fail_msg)
                            
                            st.session_state.scraped_brand_data.append(scraped_data)
                            
                            for img_info in scraped_data.get('images', [])[:4]:
                                img_data = download_inspiration_image(img_info['url'])
                                if img_data:
                                    img_type = img_info.get('type', 'general')
                                    type_labels = {
                                        'hero': 'Hero Image',
                                        'background': 'Background',
                                        'lifestyle': 'Lifestyle',
                                        'product': 'Product',
                                        'general': 'Brand Image'
                                    }
                                    st.session_state.inspiration_images.append({
                                        'data': img_data,
                                        'name': img_info.get('alt', '') or type_labels.get(img_type, 'Image'),
                                        'source': scraped_data.get('brand_elements', {}).get('title', url),
                                        'type': img_type,
                                        'url': img_info['url']
                                    })
                                    total_images += 1
                            
                            # Store scraped videos
                            for video_info in scraped_data.get('videos', []):
                                st.session_state.inspiration_videos.append({
                                    'url': video_info.get('url', ''),
                                    'type': video_info.get('type', 'unknown'),
                                    'poster': video_info.get('poster', ''),
                                    'source': scraped_data.get('brand_elements', {}).get('title', url)
                                })
                    
                    progress_bar.progress(1.0)
                    status_text.empty()
                    
                    total_videos = len(st.session_state.inspiration_videos)
                    
                    if total_images > 0 or total_videos > 0:
                        msg = f"Found {total_images} inspiration images"
                        if total_videos > 0:
                            msg += f" and {total_videos} videos"
                        msg += f" from {len(urls_to_scrape)} website(s)!"
                        st.success(msg)
                    else:
                        st.warning("No downloadable images or videos found. Try different URLs.")
                    
                    # Run sub-agent text analysis on scraped brand text
                    all_brand_text = {
                        'headlines': [],
                        'taglines': [],
                        'key_messaging': [],
                        'calls_to_action': [],
                        'value_propositions': []
                    }
                    
                    for scraped in st.session_state.scraped_brand_data:
                        brand_text = scraped.get('brand_text', {})
                        for key in all_brand_text:
                            all_brand_text[key].extend(brand_text.get(key, []))
                    
                    # Check if there's text to analyze
                    has_text = any(len(v) > 0 for v in all_brand_text.values())
                    
                    if has_text and gemini_client:
                        with st.spinner("🤖 Epistemic Signal Architect analyzing brand messaging..."):
                            storage_client = st.session_state.get('storage_client')
                            inspiration_source = ", ".join([s.get('brand_elements', {}).get('title', 'Unknown') for s in st.session_state.scraped_brand_data])
                            
                            text_analysis = analyze_brand_text_with_subagent(
                                gemini_client, 
                                all_brand_text, 
                                inspiration_source,
                                storage_client
                            )
                            
                            if text_analysis.get('analysis'):
                                st.session_state.inspiration_text_analysis = text_analysis
                                st.success(f"✅ {text_analysis.get('sub_agent_name', 'Sub-agent')} completed text analysis!")
                            elif text_analysis.get('error'):
                                st.warning(f"Text analysis incomplete: {text_analysis['error']}")
                    
                    # Also trigger image analysis if images were scraped
                    if st.session_state.inspiration_images and gemini_client:
                        with st.spinner("📸 Photocognition Systems Architect analyzing brand imagery..."):
                            storage_client = st.session_state.get('storage_client')
                            inspiration_source = ", ".join([s.get('brand_elements', {}).get('title', 'Unknown') for s in st.session_state.scraped_brand_data])
                            
                            image_analysis = analyze_brand_images_with_subagent(
                                gemini_client,
                                st.session_state.inspiration_images,
                                inspiration_source,
                                storage_client
                            )
                            
                            if image_analysis.get('analysis'):
                                st.session_state.inspiration_image_analysis = image_analysis
                                st.success(f"✅ {image_analysis.get('sub_agent_name', 'Sub-agent')} analyzed {image_analysis.get('images_analyzed', 0)} images!")
                            elif image_analysis.get('error'):
                                st.warning(f"Image analysis incomplete: {image_analysis['error']}")
                    
                    # Trigger video analysis if videos were scraped
                    if st.session_state.inspiration_videos and gemini_client:
                        with st.spinner("🎬 Aesthesis Epistemic Architect analyzing brand videos..."):
                            storage_client = st.session_state.get('storage_client')
                            inspiration_source = ", ".join([s.get('brand_elements', {}).get('title', 'Unknown') for s in st.session_state.scraped_brand_data])
                            
                            video_analysis = analyze_brand_videos_with_subagent(
                                gemini_client,
                                st.session_state.inspiration_videos,
                                inspiration_source,
                                storage_client
                            )
                            
                            if video_analysis.get('analysis'):
                                st.session_state.inspiration_video_analysis = video_analysis
                                st.success(f"✅ {video_analysis.get('sub_agent_name', 'Sub-agent')} analyzed {video_analysis.get('videos_analyzed', 0)} videos!")
                            elif video_analysis.get('error'):
                                st.warning(f"Video analysis incomplete: {video_analysis['error']}")
                    
                    st.rerun()
        
        if st.session_state.inspiration_images:
            st.markdown("**Inspiration Imagery:**")
            
            type_icons = {
                'hero': '🖼️',
                'background': '🌄',
                'lifestyle': '👥',
                'product': '📦',
                'general': '🎨'
            }
            
            cols = st.columns(min(len(st.session_state.inspiration_images), 4))
            for idx, img_data in enumerate(st.session_state.inspiration_images):
                with cols[idx % 4]:
                    img_type = img_data.get('type', 'general')
                    icon = type_icons.get(img_type, '🎨')
                    type_label = img_type.capitalize()
                    caption = f"{icon} {type_label}"
                    if img_data.get('source'):
                        caption += f" - {img_data.get('source', '')[:20]}"
                    st.image(img_data['data'], caption=caption, use_container_width=True)
            
            image_types = [img.get('type', 'general') for img in st.session_state.inspiration_images]
            type_counts = {}
            for t in image_types:
                type_counts[t] = type_counts.get(t, 0) + 1
            
            type_summary = ", ".join([f"{count} {type_icons.get(t, '')} {t}" for t, count in type_counts.items()])
            st.caption(f"**Imagery breakdown:** {type_summary}")
            
            col_clear, col_info = st.columns(2)
            with col_clear:
                if st.button("🗑️ Clear Inspiration Data", key="clear_inspiration"):
                    st.session_state.inspiration_images = []
                    st.session_state.inspiration_videos = []
                    st.session_state.scraped_brand_data = []
                    st.session_state.inspiration_text_analysis = {}
                    st.session_state.inspiration_image_analysis = {}
                    st.session_state.inspiration_video_analysis = {}
                    st.rerun()
            with col_info:
                video_count = len(st.session_state.inspiration_videos)
                info_text = f"{len(st.session_state.inspiration_images)} images"
                if video_count > 0:
                    info_text += f", {video_count} videos"
                info_text += f" from {len(st.session_state.scraped_brand_data)} source(s)"
                st.caption(info_text)
        
        if st.session_state.scraped_brand_data:
            col_colors, col_style = st.columns(2)
            
            with col_colors:
                with st.expander("🎨 Colors from Inspiration", expanded=True):
                    all_colors = []
                    for data in st.session_state.scraped_brand_data:
                        all_colors.extend(data.get('colors', []))
                    unique_colors = list(set(all_colors))[:12]
                    
                    if unique_colors:
                        color_html = '<div style="display: flex; flex-wrap: wrap; gap: 8px;">'
                        for color in unique_colors:
                            color_html += f'<div style="width: 40px; height: 40px; background: {color}; border-radius: 8px; border: 1px solid #475569;" title="{color}"></div>'
                        color_html += '</div>'
                        st.markdown(color_html, unsafe_allow_html=True)
                    else:
                        st.caption("No colors extracted yet")
            
            with col_style:
                with st.expander("📸 Imagery Style Insights", expanded=True):
                    has_hero = any(d.get('imagery_style', {}).get('has_hero_imagery') for d in st.session_state.scraped_brand_data)
                    has_lifestyle = any(d.get('imagery_style', {}).get('has_lifestyle_photos') for d in st.session_state.scraped_brand_data)
                    has_product = any(d.get('imagery_style', {}).get('has_product_photos') for d in st.session_state.scraped_brand_data)
                    has_background = any(d.get('imagery_style', {}).get('has_background_imagery') for d in st.session_state.scraped_brand_data)
                    
                    insights = []
                    if has_hero:
                        insights.append("🖼️ **Hero imagery** - Bold, attention-grabbing visuals")
                    if has_lifestyle:
                        insights.append("👥 **Lifestyle photos** - Human-centered, relatable content")
                    if has_product:
                        insights.append("📦 **Product photography** - Clean, focused product shots")
                    if has_background:
                        insights.append("🌄 **Atmospheric backgrounds** - Mood-setting imagery")
                    
                    if insights:
                        for insight in insights:
                            st.markdown(insight)
                    else:
                        st.caption("General brand imagery detected")
        
        # Display scraped text from inspiration sites
        if st.session_state.scraped_brand_data:
            all_brand_text = {
                'headlines': [],
                'taglines': [],
                'key_messaging': [],
                'calls_to_action': [],
                'value_propositions': []
            }
            
            for scraped in st.session_state.scraped_brand_data:
                brand_text = scraped.get('brand_text', {})
                for key in all_brand_text:
                    all_brand_text[key].extend(brand_text.get(key, []))
            
            has_text = any(len(v) > 0 for v in all_brand_text.values())
            
            if has_text:
                with st.expander("📝 Scraped Brand Messaging", expanded=False):
                    if all_brand_text.get('headlines'):
                        st.markdown("**Headlines:**")
                        for h in list(dict.fromkeys(all_brand_text['headlines']))[:5]:
                            st.markdown(f"- {h}")
                    
                    if all_brand_text.get('taglines'):
                        st.markdown("**Taglines/Slogans:**")
                        for t in list(dict.fromkeys(all_brand_text['taglines']))[:5]:
                            st.markdown(f"- _{t}_")
                    
                    if all_brand_text.get('key_messaging'):
                        st.markdown("**Key Messaging:**")
                        for m in list(dict.fromkeys(all_brand_text['key_messaging']))[:5]:
                            st.markdown(f"- {m[:150]}...")
                    
                    if all_brand_text.get('calls_to_action'):
                        st.markdown("**Calls to Action:**")
                        ctas = list(dict.fromkeys(all_brand_text['calls_to_action']))[:6]
                        st.markdown(" | ".join([f"`{cta}`" for cta in ctas]))
                    
                    if all_brand_text.get('value_propositions'):
                        st.markdown("**Value Propositions:**")
                        for v in list(dict.fromkeys(all_brand_text['value_propositions']))[:5]:
                            st.markdown(f"- {v}")
        
        # Display sub-agent text analysis
        if st.session_state.inspiration_text_analysis.get('analysis'):
            st.markdown("---")
            analysis_data = st.session_state.inspiration_text_analysis
            sub_agent_name = analysis_data.get('sub_agent_name', 'Epistemic Signal Architect')
            
            st.markdown(f"### 🤖 {sub_agent_name} Analysis")
            st.markdown('<p style="color: #94a3b8;">Sub-agent report on brand messaging patterns</p>', unsafe_allow_html=True)
            
            with st.expander("📊 View Full Text Analysis", expanded=True):
                st.markdown(analysis_data['analysis'])
            
            col_clear_analysis, col_rerun = st.columns(2)
            with col_clear_analysis:
                if st.button("🗑️ Clear Analysis", key="clear_text_analysis"):
                    st.session_state.inspiration_text_analysis = {}
                    st.rerun()
            with col_rerun:
                if st.button("🔄 Re-analyze Text", key="rerun_text_analysis"):
                    if st.session_state.scraped_brand_data and gemini_client:
                        all_text = {
                            'headlines': [],
                            'taglines': [],
                            'key_messaging': [],
                            'calls_to_action': [],
                            'value_propositions': []
                        }
                        for scraped in st.session_state.scraped_brand_data:
                            brand_text = scraped.get('brand_text', {})
                            for key in all_text:
                                all_text[key].extend(brand_text.get(key, []))
                        
                        with st.spinner(f"🤖 {sub_agent_name} re-analyzing..."):
                            storage_client = st.session_state.get('storage_client')
                            inspiration_source = ", ".join([s.get('brand_elements', {}).get('title', 'Unknown') for s in st.session_state.scraped_brand_data])
                            
                            new_analysis = analyze_brand_text_with_subagent(
                                gemini_client, 
                                all_text, 
                                inspiration_source,
                                storage_client
                            )
                            
                            if new_analysis.get('analysis'):
                                st.session_state.inspiration_text_analysis = new_analysis
                                st.success("Analysis updated!")
                                st.rerun()
        
        # Display sub-agent image analysis
        if st.session_state.inspiration_image_analysis.get('analysis'):
            st.markdown("---")
            image_analysis_data = st.session_state.inspiration_image_analysis
            image_sub_agent_name = image_analysis_data.get('sub_agent_name', 'Photocognition Systems Architect')
            
            st.markdown(f"### 📸 {image_sub_agent_name} Analysis")
            st.markdown(f'<p style="color: #94a3b8;">Sub-agent report on visual brand elements ({image_analysis_data.get("images_analyzed", 0)} images analyzed)</p>', unsafe_allow_html=True)
            
            with st.expander("🖼️ View Full Image Analysis", expanded=True):
                st.markdown(image_analysis_data['analysis'])
            
            col_clear_img_analysis, col_rerun_img = st.columns(2)
            with col_clear_img_analysis:
                if st.button("🗑️ Clear Image Analysis", key="clear_image_analysis"):
                    st.session_state.inspiration_image_analysis = {}
                    st.rerun()
            with col_rerun_img:
                if st.button("🔄 Re-analyze Images", key="rerun_image_analysis"):
                    if st.session_state.inspiration_images and gemini_client:
                        with st.spinner(f"📸 {image_sub_agent_name} re-analyzing..."):
                            storage_client = st.session_state.get('storage_client')
                            inspiration_source = ", ".join([s.get('brand_elements', {}).get('title', 'Unknown') for s in st.session_state.scraped_brand_data])
                            
                            new_image_analysis = analyze_brand_images_with_subagent(
                                gemini_client,
                                st.session_state.inspiration_images,
                                inspiration_source,
                                storage_client
                            )
                            
                            if new_image_analysis.get('analysis'):
                                st.session_state.inspiration_image_analysis = new_image_analysis
                                st.success("Image analysis updated!")
                                st.rerun()
        
        # Display inspiration videos
        if st.session_state.inspiration_videos:
            st.markdown("---")
            st.markdown("**Inspiration Videos:**")
            
            video_type_icons = {
                'youtube': '📺',
                'vimeo': '🎬',
                'wistia': '🎥',
                'hosted': '📹',
                'unknown': '🎞️'
            }
            
            for idx, video in enumerate(st.session_state.inspiration_videos[:6]):
                video_type = video.get('type', 'unknown')
                icon = video_type_icons.get(video_type, '🎞️')
                video_url = video.get('url', '')
                source = video.get('source', 'Unknown')
                
                # Display video info
                st.markdown(f"{icon} **{video_type.capitalize()}** video from {source[:30]}")
                if video_url:
                    st.caption(f"URL: {video_url[:60]}...")
        
        # Display sub-agent video analysis
        if st.session_state.inspiration_video_analysis.get('analysis'):
            st.markdown("---")
            video_analysis_data = st.session_state.inspiration_video_analysis
            video_sub_agent_name = video_analysis_data.get('sub_agent_name', 'Aesthesis Epistemic Architect')
            
            st.markdown(f"### 🎬 {video_sub_agent_name} Analysis")
            st.markdown(f'<p style="color: #94a3b8;">Sub-agent report on video content strategy ({video_analysis_data.get("videos_analyzed", 0)} videos analyzed)</p>', unsafe_allow_html=True)
            
            with st.expander("📹 View Full Video Analysis", expanded=True):
                st.markdown(video_analysis_data['analysis'])
            
            col_clear_vid_analysis, col_rerun_vid = st.columns(2)
            with col_clear_vid_analysis:
                if st.button("🗑️ Clear Video Analysis", key="clear_video_analysis"):
                    st.session_state.inspiration_video_analysis = {}
                    st.rerun()
            with col_rerun_vid:
                if st.button("🔄 Re-analyze Videos", key="rerun_video_analysis"):
                    if st.session_state.inspiration_videos and gemini_client:
                        with st.spinner(f"🎬 {video_sub_agent_name} re-analyzing..."):
                            storage_client = st.session_state.get('storage_client')
                            inspiration_source = ", ".join([s.get('brand_elements', {}).get('title', 'Unknown') for s in st.session_state.scraped_brand_data])
                            
                            new_video_analysis = analyze_brand_videos_with_subagent(
                                gemini_client,
                                st.session_state.inspiration_videos,
                                inspiration_source,
                                storage_client
                            )
                            
                            if new_video_analysis.get('analysis'):
                                st.session_state.inspiration_video_analysis = new_video_analysis
                                st.success("Video analysis updated!")
                                st.rerun()
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("💾 Save Brand Profile", type="primary", use_container_width=True):
                if not brand_name:
                    st.warning("Please enter a brand name.")
                else:
                    # Save brand profile with website data
                    own_website_data = st.session_state.get('own_website_data', {})
                    website_colors = st.session_state.get('website_colors', [])
                    
                    st.session_state.brand_profile = {
                        'brand_name': brand_name,
                        'industry': industry,
                        'website': website,
                        'description': brand_description,
                        'target_audience': target_audience,
                        'website_colors': website_colors,
                        'website_data': own_website_data
                    }
                    
                    # Store uploaded images
                    if uploaded_files:
                        for file in uploaded_files:
                            image_bytes = file.getvalue()
                            image_base64 = base64.b64encode(image_bytes).decode('utf-8')
                            mime_type = file.type or 'image/png'
                            st.session_state.uploaded_brand_images.append({
                                'data': f"data:{mime_type};base64,{image_base64}",
                                'name': file.name
                            })
                    
                    st.success(f"Brand profile saved for '{brand_name}'! Scroll down to analyze your brand.")
                    st.rerun()
        
        with col2:
            if st.button("🔄 Start Fresh", use_container_width=True):
                st.session_state.brand_profile = {}
                st.session_state.brand_analysis = ""
                st.session_state.brand_guidelines = {}
                st.session_state.uploaded_brand_images = []
                st.session_state.inspiration_images = []
                st.session_state.inspiration_videos = []
                st.session_state.scraped_brand_data = []
                st.session_state.chat_history = []
                st.session_state.inspiration_text_analysis = {}
                st.session_state.inspiration_image_analysis = {}
                st.session_state.inspiration_video_analysis = {}
                st.rerun()
    
        # ANALYZE SECTION (within Brand tab)
        st.markdown("---")
        
        # Check if guidelines already exist
        has_existing_guidelines = bool(st.session_state.brand_guidelines and any(v and v.strip() for v in st.session_state.brand_guidelines.values()))
        guidelines_imported = st.session_state.get('guidelines_imported', False)
        
        if has_existing_guidelines:
            filled_count = sum(1 for v in st.session_state.brand_guidelines.values() if v and v.strip())
            if guidelines_imported:
                st.markdown("### ✅ Guidelines Loaded")
                st.markdown(f'<p style="color: #94a3b8;">You have <strong>{filled_count}</strong> guideline sections loaded. Go to the <strong>Guidelines</strong> tab to view/edit, or re-analyze below to enhance them.</p>', unsafe_allow_html=True)
            else:
                st.markdown("### ✅ Guidelines Generated")
                st.markdown(f'<p style="color: #94a3b8;">Your brand has <strong>{filled_count}</strong> guideline sections. Go to the <strong>Guidelines</strong> tab to view/edit, or re-analyze below.</p>', unsafe_allow_html=True)
        else:
            st.markdown("### Analyze Brand")
            st.markdown('<p style="color: #94a3b8;">AI will analyze your brand and create an initial profile with guidelines</p>', unsafe_allow_html=True)
        
        # Check if brand profile exists
        if not st.session_state.brand_profile.get('brand_name'):
            st.warning("Please set up your brand first in the Brand Setup tab.")
        else:
            brand_name = st.session_state.brand_profile['brand_name']
            
            # Show current brand info
            st.markdown(f"""
            <div class="agent-card">
                <h4 style="color: #f1f5f9; margin: 0 0 0.5rem 0;">🏢 {brand_name}</h4>
                <p style="color: #94a3b8; margin: 0;">
                    {st.session_state.brand_profile.get('industry', 'Industry not specified')} • 
                    {st.session_state.brand_profile.get('target_audience', 'Audience not specified')}
                </p>
            </div>
            """, unsafe_allow_html=True)
            
            # Show uploaded images
            if st.session_state.uploaded_brand_images:
                st.markdown("**Brand Assets to Analyze:**")
                cols = st.columns(min(len(st.session_state.uploaded_brand_images), 4))
                for idx, img_data in enumerate(st.session_state.uploaded_brand_images):
                    with cols[idx % 4]:
                        st.image(img_data['data'], use_container_width=True)
            
            # Show inspiration images
            if st.session_state.inspiration_images:
                st.markdown("**Inspiration Images:**")
                cols = st.columns(min(len(st.session_state.inspiration_images), 4))
                for idx, img_data in enumerate(st.session_state.inspiration_images):
                    with cols[idx % 4]:
                        st.image(img_data['data'], caption=img_data.get('source', ''), use_container_width=True)
            
            st.markdown("---")
            
            # Analysis options
            col1, col2 = st.columns(2)
            with col1:
                analysis_depth = st.selectbox(
                    "Analysis Depth",
                    ["Quick Analysis", "Comprehensive Analysis", "Visual Identity Focus"],
                    key="analysis_depth"
                )
            with col2:
                num_images = len(st.session_state.uploaded_brand_images)
                if num_images > 1:
                    max_images = min(num_images, 15)
                    images_to_analyze = st.slider(
                        "Images to Analyze",
                        min_value=1,
                        max_value=max_images,
                        value=min(max_images, 10),
                        help="More images = more thorough analysis but takes longer"
                    )
                elif num_images == 1:
                    st.info("1 image available for analysis")
                    images_to_analyze = 1
                else:
                    images_to_analyze = 0
            
            # Button text changes based on whether guidelines exist
            button_label = "🔄 Re-analyze & Regenerate Guidelines" if has_existing_guidelines else "🔍 Analyze Brand & Generate Guidelines"
            if st.button(button_label, type="primary", use_container_width=True):
                with st.spinner(f"Analyzing {brand_name}..."):
                    profile = st.session_state.brand_profile
                    
                    visual_analysis = ""
                    if st.session_state.uploaded_brand_images and gemini_client:
                        st.info(f"Analyzing {images_to_analyze} visual assets with Gemini Vision...")
                        for img_data in st.session_state.uploaded_brand_images[:images_to_analyze]:
                            try:
                                img_analysis = analyze_image_with_guidelines(
                                    gemini_client,
                                    img_data['data'],
                                    {'context': 'Analyze this brand asset for colors, typography, style, and brand personality.'}
                                )
                                visual_analysis += f"\n\n**{img_data.get('name', 'Image')} Analysis:**\n{img_analysis}"
                            except Exception as e:
                                print(f"Error analyzing image: {e}")
                    
                    # Build website colors context
                    website_context = ""
                    if profile.get('website_colors'):
                        website_context = f"""
**YOUR BRAND'S CURRENT COLORS (from website):**
{', '.join(profile.get('website_colors', []))}
"""
                    if profile.get('website_data'):
                        web_data = profile.get('website_data', {})
                        imagery = web_data.get('imagery_style', {})
                        if any(imagery.values()):
                            style_notes = []
                            if imagery.get('has_hero_imagery'):
                                style_notes.append("hero/banner imagery")
                            if imagery.get('has_lifestyle_photos'):
                                style_notes.append("lifestyle photography")
                            if imagery.get('has_product_photos'):
                                style_notes.append("product photography")
                            if imagery.get('has_background_imagery'):
                                style_notes.append("atmospheric backgrounds")
                            website_context += f"\n**YOUR CURRENT IMAGERY STYLE:** {', '.join(style_notes)}"
                    
                    # Build inspiration context with imagery aesthetics
                    inspiration_context = ""
                    if st.session_state.scraped_brand_data:
                        inspiration_sources = [d.get('brand_elements', {}).get('title', 'Unknown') for d in st.session_state.scraped_brand_data]
                        inspiration_colors = []
                        imagery_styles = []
                        image_types_found = set()
                        
                        for d in st.session_state.scraped_brand_data:
                            inspiration_colors.extend(d.get('colors', []))
                            style_info = d.get('imagery_style', {})
                            if style_info.get('has_hero_imagery'):
                                image_types_found.add('hero/banner imagery')
                            if style_info.get('has_lifestyle_photos'):
                                image_types_found.add('lifestyle photography')
                            if style_info.get('has_product_photos'):
                                image_types_found.add('product photography')
                            if style_info.get('has_background_imagery'):
                                image_types_found.add('atmospheric backgrounds')
                        
                        unique_colors = list(set(inspiration_colors))[:8]
                        
                        inspiration_context = f"""
**BRAND INSPIRATION AESTHETIC:**
**Inspiration Sources:** {', '.join(inspiration_sources)}
**Colors from Inspiration:** {', '.join(unique_colors) if unique_colors else 'None extracted'}
**Imagery Styles Observed:** {', '.join(image_types_found) if image_types_found else 'General brand imagery'}
**Number of Inspiration Images:** {len(st.session_state.inspiration_images)}

Please incorporate these aesthetic elements into your brand analysis and guidelines. Focus on:
- Photography style and mood (lifestyle, product, editorial, etc.)
- Visual composition and layout approaches
- Color temperature and atmosphere
- Overall brand feeling and emotional resonance
"""
                    
                    # Include sub-agent text analysis if available
                    subagent_report = ""
                    if st.session_state.inspiration_text_analysis.get('analysis'):
                        subagent_name = st.session_state.inspiration_text_analysis.get('sub_agent_name', 'Epistemic Signal Architect')
                        subagent_analysis = st.session_state.inspiration_text_analysis.get('analysis', '')
                        subagent_report = f"""

**SUB-AGENT REPORT: {subagent_name}**
The following messaging analysis was prepared by the {subagent_name} sub-agent who analyzed the brand text/wording from inspiration websites:

{subagent_analysis[:3000]}

Please integrate these messaging insights into your brand analysis and guidelines recommendations. The sub-agent has identified key linguistic patterns, tone characteristics, and messaging strategies that should inform the brand voice and communication guidelines.
"""
                    
                    # Include sub-agent image analysis if available
                    image_subagent_report = ""
                    if st.session_state.inspiration_image_analysis.get('analysis'):
                        image_subagent_name = st.session_state.inspiration_image_analysis.get('sub_agent_name', 'Photocognition Systems Architect')
                        image_subagent_analysis = st.session_state.inspiration_image_analysis.get('analysis', '')
                        images_analyzed = st.session_state.inspiration_image_analysis.get('images_analyzed', 0)
                        image_subagent_report = f"""

**SUB-AGENT REPORT: {image_subagent_name}**
The following visual analysis was prepared by the {image_subagent_name} sub-agent who analyzed {images_analyzed} brand images from inspiration websites:

{image_subagent_analysis[:3000]}

Please integrate these visual insights into your brand analysis and guidelines recommendations. The sub-agent has identified key visual patterns, color strategies, photography styles, and design elements that should inform the visual identity guidelines.
"""
                    
                    # Include sub-agent video analysis if available
                    video_subagent_report = ""
                    if st.session_state.inspiration_video_analysis.get('analysis'):
                        video_subagent_name = st.session_state.inspiration_video_analysis.get('sub_agent_name', 'Aesthesis Epistemic Architect')
                        video_subagent_analysis = st.session_state.inspiration_video_analysis.get('analysis', '')
                        videos_analyzed = st.session_state.inspiration_video_analysis.get('videos_analyzed', 0)
                        video_subagent_report = f"""

**SUB-AGENT REPORT: {video_subagent_name}**
The following video content analysis was prepared by the {video_subagent_name} sub-agent who analyzed {videos_analyzed} brand videos from inspiration websites:

{video_subagent_analysis[:3000]}

Please integrate these video content insights into your brand analysis and guidelines recommendations. The sub-agent has identified video production approaches, content strategies, and motion design patterns that should inform video and multimedia brand guidelines.
"""
                    
                    # Build comprehensive analysis prompt
                    depth_prompts = {
                        "Quick Analysis": "Provide a concise brand analysis with key insights.",
                        "Comprehensive Analysis": "Provide a detailed, comprehensive brand analysis covering all aspects.",
                        "Visual Identity Focus": "Focus primarily on visual identity, colors, typography, and design elements."
                    }
                    
                    analysis_prompt = f"""
Analyze this brand and create a comprehensive brand profile:

**Brand Name:** {profile.get('brand_name', '')}
**Industry:** {profile.get('industry', 'Not specified')}
**Description:** {profile.get('description', 'Not provided')}
**Target Audience:** {profile.get('target_audience', 'Not specified')}
**Website:** {profile.get('website', 'Not provided')}

{website_context}
{f"**Visual Asset Analysis:**{visual_analysis}" if visual_analysis else ""}
{inspiration_context}
{subagent_report}
{image_subagent_report}
{video_subagent_report}

{depth_prompts[analysis_depth]}

Please provide:
1. **Brand Positioning**: Current market position and competitive landscape
2. **Brand Personality**: Key traits and characteristics
3. **Visual Identity Assessment**: Colors, typography, imagery style (based on provided assets or description)
4. **Strengths**: What the brand does well
5. **Opportunities**: Areas for improvement or evolution
6. **Recommended Brand Guidelines**: Suggested guidelines for consistency

Be specific and actionable in your recommendations.
"""
                    
                    # Get analysis from selected AI provider
                    messages = [{"role": "user", "content": analysis_prompt}]
                    analysis_result = chat_with_agent(
                        gemini_client,
                        agent.get('system_prompt', '') + "\n\nYou are an expert brand strategist. Analyze brands deeply and provide actionable insights.",
                        messages,
                        grok_client=grok_client
                    )
                    
                    st.session_state.brand_analysis = analysis_result
                    
                    # Auto-generate initial guidelines
                    st.info("Generating brand guidelines...")
                    brand_info = {
                        'brand_name': profile.get('brand_name', ''),
                        'industry': profile.get('industry', ''),
                        'target_audience': profile.get('target_audience', ''),
                        'brand_personality': profile.get('description', ''),
                        'additional_context': f"Based on analysis:\n{analysis_result[:1500]}",
                        'custom_directions': visual_analysis[:500] if visual_analysis else ''
                    }
                    
                    generated_guidelines = generate_brand_guidelines(gemini_client, brand_info)
                    if generated_guidelines:
                        st.session_state.brand_guidelines = generated_guidelines
                        st.session_state.guidelines_imported = False  # Clear import flag since we regenerated
                    
                    st.success("Analysis complete! Guidelines generated. Check the Guidelines tab to review and the Chat tab to refine.")
                    st.rerun()
            
            # Display analysis results
            if st.session_state.brand_analysis:
                st.markdown("---")
                st.markdown("### Brand Analysis Results")
                st.markdown(st.session_state.brand_analysis)
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("📋 View Guidelines", use_container_width=True):
                        st.info("Go to the Guidelines tab to view and edit your brand guidelines.")
                with col2:
                    if st.button("🔄 Re-analyze", use_container_width=True):
                        st.session_state.brand_analysis = ""
                        st.rerun()
    
    # TAB 2: Guidelines
    with tab2:
        st.markdown("### Brand Guidelines")
        st.markdown('<p style="color: #94a3b8;">View and refine your auto-generated brand guidelines</p>', unsafe_allow_html=True)
        
        # Import existing guidelines section
        with st.expander("📥 Import Existing Guidelines", expanded=not any(st.session_state.brand_guidelines.values())):
            st.markdown('<p style="color: #94a3b8;">Already have brand guidelines? Upload a file or paste them below.</p>', unsafe_allow_html=True)
            
            import_tab1, import_tab2 = st.tabs(["📄 Upload File", "📋 Paste Text"])
            
            with import_tab1:
                uploaded_guidelines = st.file_uploader(
                    "Upload guidelines file (TXT, MD, JSON, DOC, or DOCX)",
                    type=['txt', 'md', 'json', 'doc', 'docx'],
                    key="guidelines_file_upload"
                )
                
                if uploaded_guidelines:
                    try:
                        content = ""
                        
                        if uploaded_guidelines.name.endswith('.docx'):
                            from docx import Document
                            import io
                            doc = Document(io.BytesIO(uploaded_guidelines.read()))
                            content = "\n\n".join([para.text for para in doc.paragraphs if para.text.strip()])
                        elif uploaded_guidelines.name.endswith('.doc'):
                            st.warning("Legacy .doc format detected. For best results, please save as .docx and re-upload.")
                            content = uploaded_guidelines.read().decode('utf-8', errors='ignore')
                        else:
                            content = uploaded_guidelines.read().decode('utf-8')
                        
                        if uploaded_guidelines.name.endswith('.json'):
                            imported = json.loads(content)
                            if isinstance(imported, dict):
                                # Map to 20-section format, checking both new and legacy keys
                                new_guidelines = {
                                    # Section 01: Identity
                                    '01. Wordmark': imported.get('01. Wordmark', imported.get('Identity_Wordmark', imported.get('Logo Usage', ''))),
                                    '02. Submark': imported.get('02. Submark', imported.get('Identity_Submark', '')),
                                    '03. Clearspace & Size': imported.get('03. Clearspace & Size', imported.get('Identity_Clearspace_Size', '')),
                                    '04. Placement': imported.get('04. Placement', imported.get('Identity_Placement', '')),
                                    '05. Media Icons': imported.get('05. Media Icons', imported.get('Identity_Media_Icons', '')),
                                    '06. Incorrect Usage': imported.get('06. Incorrect Usage', imported.get('Identity_Incorrect_Usage', '')),
                                    # Section 02: Color
                                    '07. Color Overview': imported.get('07. Color Overview', imported.get('Color_Overview', imported.get('Brand Colors', ''))),
                                    '08. Primary Palette': imported.get('08. Primary Palette', imported.get('Color_Primary_Palette', '')),
                                    '09. Secondary Palette': imported.get('09. Secondary Palette', imported.get('Color_Secondary_Palette', '')),
                                    '10. Color Usage & Pairings': imported.get('10. Color Usage & Pairings', imported.get('Color_Usage_Pairings', '')),
                                    # Section 03: Typography
                                    '11. Primary Typeface': imported.get('11. Primary Typeface', imported.get('Typography_Primary', imported.get('Typography', ''))),
                                    '12. Secondary Typeface': imported.get('12. Secondary Typeface', imported.get('Typography_Secondary', '')),
                                    '13. Type Style & Alignment': imported.get('13. Type Style & Alignment', imported.get('Typography_Style_Alignment', '')),
                                    # Section 04: Visual Elements
                                    '14. Photography': imported.get('14. Photography', imported.get('Visual_Photography', imported.get('Visual Style', ''))),
                                    '15. Iconography': imported.get('15. Iconography', imported.get('Visual_Iconography', '')),
                                    '16. Motion': imported.get('16. Motion', imported.get('Visual_Motion', '')),
                                    # Section 05: Applications
                                    '17. Digital Applications': imported.get('17. Digital Applications', imported.get('Applications_Digital', imported.get('Digital Guidelines', ''))),
                                    '18. Social Media': imported.get('18. Social Media', imported.get('Applications_Social', '')),
                                    '19. Print Applications': imported.get('19. Print Applications', imported.get('Applications_Print', imported.get('Brand Applications', ''))),
                                    '20. Voice & Messaging': imported.get('20. Voice & Messaging', imported.get('Messaging_Voice', imported.get('Tone & Voice', imported.get('Other Guidelines', '')))),
                                    '21. AI Script Creation': imported.get('21. AI Script Creation', imported.get('Production_AI_Scripts', '')),
                                    '22. Filming Guidelines': imported.get('22. Filming Guidelines', imported.get('Production_Filming', ''))
                                }
                                st.session_state.brand_guidelines = new_guidelines
                                st.success("Guidelines imported from JSON!")
                                st.rerun()
                        else:
                            # For text/md files, add to Voice & Messaging section
                            st.session_state.brand_guidelines['20. Voice & Messaging'] = content
                            st.success("Guidelines imported! Content added to 'Voice & Messaging'. You can redistribute to other sections as needed.")
                            st.rerun()
                    except Exception as e:
                        st.error(f"Error reading file: {str(e)}")
            
            with import_tab2:
                st.markdown("**Paste your existing guidelines below. Content will be imported for review and editing.**")
                paste_content = st.text_area(
                    "Paste Complete Guidelines",
                    placeholder="Paste your existing brand guidelines here. Content will be imported to the Voice & Messaging section, then you can copy/paste to redistribute across the 20 sections.",
                    height=300,
                    key="paste_full_guidelines"
                )
                
                if st.button("📥 Import Pasted Guidelines", type="primary", use_container_width=True):
                    if paste_content.strip():
                        st.session_state.brand_guidelines['20. Voice & Messaging'] = paste_content
                        st.success("Guidelines imported to 'Voice & Messaging'! Expand each section above to copy/paste content to the appropriate places.")
                        st.rerun()
                    else:
                        st.warning("Please paste some content first.")
        
        # Output Template section
        with st.expander("📄 Output Template", expanded=False):
            st.markdown('<p style="color: #94a3b8;">Upload a template file to define the default format for generated guidelines and reports.</p>', unsafe_allow_html=True)
            
            # Initialize template in session state
            if 'output_template' not in st.session_state:
                st.session_state.output_template = ""
            
            template_file = st.file_uploader(
                "Upload template file (TXT, MD, DOC, DOCX)",
                type=['txt', 'md', 'doc', 'docx'],
                key="template_file_upload",
                help="Upload a document to use as the template structure for generated guidelines"
            )
            
            if template_file:
                try:
                    if template_file.name.endswith('.docx'):
                        from docx import Document
                        import io
                        doc = Document(io.BytesIO(template_file.read()))
                        template_content = "\n\n".join([para.text for para in doc.paragraphs if para.text.strip()])
                    elif template_file.name.endswith('.doc'):
                        st.warning("Legacy .doc format detected. For best results, save as .docx.")
                        template_content = template_file.read().decode('utf-8', errors='ignore')
                    else:
                        template_content = template_file.read().decode('utf-8')
                    
                    st.session_state.output_template = template_content
                    st.success(f"Template loaded: {template_file.name}")
                except Exception as e:
                    st.error(f"Error reading template: {str(e)}")
            
            # Show current template or allow manual entry
            current_template = st.text_area(
                "Current Template (edit or paste new)",
                value=st.session_state.output_template,
                height=200,
                key="template_editor",
                placeholder="Paste or upload a template to define the structure for your brand guidelines output...\n\nExample template:\n# Brand Guidelines\n\n## Brand Identity\n[Brand overview and positioning]\n\n## Visual Standards\n[Color palette, typography, imagery]\n\n## Voice & Messaging\n[Tone, language, key messages]"
            )
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("💾 Save Template", use_container_width=True):
                    st.session_state.output_template = current_template
                    st.success("Template saved!")
            with col2:
                if st.button("🗑️ Clear Template", use_container_width=True):
                    st.session_state.output_template = ""
                    st.rerun()
            
            if st.session_state.output_template:
                st.info("This template will be used as the base structure when generating or exporting guidelines.")
        
        if not any(st.session_state.brand_guidelines.values()):
            st.info("No guidelines yet. Import existing guidelines above, or set up your brand in the Brand Setup tab and run the analysis to auto-generate guidelines.")
        else:
            # Display current brand context
            if st.session_state.brand_profile.get('brand_name'):
                st.markdown(f"**Guidelines for:** {st.session_state.brand_profile['brand_name']}")
            
            # Define 20-section structure organized by category
            guideline_sections = {
                "01 THE IDENTITY": [
                    ("01. Wordmark", "Primary wordmark design, colorways, reversed versions, usage guidelines"),
                    ("02. Submark", "Secondary/alternate mark for small applications, favicons, avatars"),
                    ("03. Clearspace & Size", "Minimum clear space around logo, minimum sizes for digital and print"),
                    ("04. Placement", "Logo placement positions, alignment rules, hierarchy"),
                    ("05. Media Icons", "Social media avatars, favicons, app icon specifications"),
                    ("06. Incorrect Usage", "Logo don'ts - what to avoid when using the identity"),
                ],
                "02 COLOR": [
                    ("07. Color Overview", "Color philosophy, palette mood, psychology and usage"),
                    ("08. Primary Palette", "Core brand colors with HEX, RGB, CMYK, Pantone codes"),
                    ("09. Secondary Palette", "Supporting accent colors with full color codes"),
                    ("10. Color Usage & Pairings", "Color ratios, approved pairings, accessibility notes"),
                ],
                "03 TYPOGRAPHY": [
                    ("11. Primary Typeface", "Main font family, weights, licensing, fallbacks"),
                    ("12. Secondary Typeface", "Supporting typeface, pairing rules"),
                    ("13. Type Style & Alignment", "Heading/body sizes, line heights, alignment rules"),
                ],
                "04 VISUAL ELEMENTS": [
                    ("14. Photography", "Photography art direction, lighting, color treatment, composition"),
                    ("15. Iconography", "Icon style, stroke weight, grid system, color usage"),
                    ("16. Motion", "Animation principles, transitions, easing, video standards"),
                ],
                "05 APPLICATIONS": [
                    ("17. Digital Applications", "Website, UI components, responsive breakpoints"),
                    ("18. Social Media", "Platform specs, templates, hashtag strategy"),
                    ("19. Print Applications", "Business cards, letterhead, signage, packaging"),
                    ("20. Voice & Messaging", "Brand voice, tone, messaging framework, sample copy"),
                    ("21. AI Script Creation", "AI prompts for scripts, video narration, ad copy templates"),
                    ("22. Filming Guidelines", "Video production specs, camera settings, lighting, shot composition"),
                ]
            }
            
            # Store all section values for saving
            section_values = {}
            
            # Render each category with expandable sections
            for category, sections in guideline_sections.items():
                st.markdown(f"""
                <div style="background: linear-gradient(90deg, rgba(99,102,241,0.2) 0%, transparent 100%); 
                            padding: 0.75rem 1rem; border-radius: 8px; margin: 1.5rem 0 1rem 0;
                            border-left: 4px solid #6366f1;">
                    <h3 style="margin: 0; color: #e2e8f0; font-size: 1.1rem;">SECTION {category}</h3>
                </div>
                """, unsafe_allow_html=True)
                
                # Display sections in this category
                for section_key, placeholder in sections:
                    with st.expander(f"📋 {section_key}", expanded=False):
                        section_values[section_key] = st.text_area(
                            section_key,
                            value=st.session_state.brand_guidelines.get(section_key, ''),
                            placeholder=placeholder,
                            height=300,
                            key=f"guidelines_{section_key.replace(' ', '_').replace('.', '').replace('&', 'and')}",
                            label_visibility="collapsed"
                        )
            
            st.markdown("---")
            
            # Action buttons
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                if st.button("💾 Save Changes", type="primary", use_container_width=True):
                    st.session_state.brand_guidelines = section_values
                    st.success("Guidelines saved!")
            
            with col2:
                current_guidelines_for_export = section_values
                brand_name_for_export = st.session_state.brand_profile.get('brand_name', 'Your Brand')
                brand_profile_for_export = st.session_state.brand_profile
                template_for_export = st.session_state.get('output_template', '')
                
                # Use template if available, otherwise default markdown
                if template_for_export:
                    export_content = generate_guidelines_export(current_guidelines_for_export, "markdown", template_for_export, brand_name_for_export, brand_profile_for_export)
                    st.download_button(
                        label="📄 Export (Template)",
                        data=export_content,
                        file_name="brand_guidelines.md",
                        mime="text/markdown",
                        use_container_width=True
                    )
                else:
                    export_md = generate_guidelines_export(current_guidelines_for_export, "markdown", None, brand_name_for_export, brand_profile_for_export)
                    st.download_button(
                        label="📄 Export MD",
                        data=export_md,
                        file_name="brand_guidelines.md",
                        mime="text/markdown",
                        use_container_width=True
                    )
            
            with col3:
                export_txt = generate_guidelines_export(current_guidelines_for_export, "text", None, brand_name_for_export, brand_profile_for_export)
                st.download_button(
                    label="📝 Export TXT",
                    data=export_txt,
                    file_name="brand_guidelines.txt",
                    mime="text/plain",
                    use_container_width=True
                )
            
            with col4:
                export_gem = generate_guidelines_export(current_guidelines_for_export, "gem", None, brand_name_for_export, brand_profile_for_export)
                st.download_button(
                    label="💎 Export Gem",
                    data=export_gem,
                    file_name=f"{brand_name_for_export.lower().replace(' ', '_')}_brand_gem.txt",
                    mime="text/plain",
                    use_container_width=True,
                    help="Export as Gemini Gem instructions - paste into Google Gemini to create a custom brand AI"
                )
            
            # Move regenerate to new row
            st.markdown("")
            regen_col1, regen_col2, regen_col3 = st.columns([1, 1, 2])
            with regen_col1:
                if st.button("🔄 Regenerate", use_container_width=True):
                    if st.session_state.brand_profile.get('brand_name'):
                        with st.spinner("Regenerating guidelines..."):
                            profile = st.session_state.brand_profile
                            brand_info = {
                                'brand_name': profile.get('brand_name', ''),
                                'industry': profile.get('industry', ''),
                                'target_audience': profile.get('target_audience', ''),
                                'brand_personality': profile.get('description', ''),
                                'additional_context': st.session_state.brand_analysis[:1500] if st.session_state.brand_analysis else '',
                                'custom_directions': ''
                            }
                            generated = generate_brand_guidelines(gemini_client, brand_info)
                            if generated:
                                st.session_state.brand_guidelines = generated
                                st.success("Guidelines regenerated!")
                                st.rerun()
                    else:
                        st.warning("Please set up your brand first.")
            
            # Sub-agent enhancement - now uses chunked processing with database persistence
            st.markdown("---")
            
            # Check for active enhancement job
            active_job = get_active_enhancement_job(db_engine) if db_engine else None
            
            if active_job:
                # Show progress and continue/cancel buttons
                pending_count = len(active_job['pending_sections'])
                completed_count = len(active_job['completed_sections'])
                total = pending_count + completed_count
                progress_pct = completed_count / total if total > 0 else 0
                
                st.markdown(f"""
                <div style="padding: 1rem; background: linear-gradient(135deg, rgba(99, 102, 241, 0.15), rgba(139, 92, 246, 0.15)); border-radius: 8px; border: 1px solid rgba(99, 102, 241, 0.4);">
                    <strong>🤖 Enhancement In Progress</strong><br>
                    <span style="color: #94a3b8;">Processing sections one at a time to prevent timeout. Progress is saved to database.</span><br>
                    <span style="color: #a5b4fc; font-weight: 500;">✅ {completed_count} of {total} sections enhanced ({int(progress_pct*100)}%)</span>
                </div>
                """, unsafe_allow_html=True)
                
                st.progress(progress_pct)
                
                col_continue, col_cancel = st.columns(2)
                with col_continue:
                    if st.button("▶️ Continue Enhancement", use_container_width=True, type="primary"):
                        # Process next section
                        storage_client = None
                        try:
                            from replit.object_storage import Client
                            storage_client = Client()
                        except:
                            pass
                        
                        with st.spinner(f"Enhancing next section..."):
                            result = process_next_enhancement_section(db_engine, gemini_client, storage_client)
                        
                        if result['status'] == 'completed':
                            st.session_state.brand_guidelines = result['guidelines']
                            st.success("✅ All sections enhanced! Your guidelines are now complete.")
                            st.rerun()
                        elif result['status'] == 'in_progress':
                            st.session_state.brand_guidelines = result['guidelines']
                            st.info(f"✅ Enhanced '{result['section_completed']}' ({result['completed_count']}/{result['total']}). Click Continue to process the next section.")
                            st.rerun()
                        elif result['status'] == 'retry_needed':
                            st.session_state.brand_guidelines = result.get('guidelines', {})
                            st.warning(result.get('message', 'Enhancement failed. Click Continue to retry.'))
                        elif result['status'] == 'error':
                            st.session_state.brand_guidelines = result.get('guidelines', {})
                            st.error(f"Error: {result.get('message', 'Unknown error')}. Click Continue to retry.")
                
                with col_cancel:
                    if st.button("⏹️ Stop & Keep Progress", use_container_width=True):
                        # Update session state with current progress and cancel job
                        st.session_state.brand_guidelines = active_job['current_guidelines']
                        cancel_enhancement_job(db_engine)
                        st.success(f"Stopped. Your {completed_count} completed sections have been saved.")
                        st.rerun()
            else:
                # No active job - show start button
                col_enhance1, col_enhance2 = st.columns([3, 1])
                with col_enhance1:
                    st.markdown("""
                    <div style="padding: 0.5rem; background: linear-gradient(135deg, rgba(99, 102, 241, 0.1), rgba(139, 92, 246, 0.1)); border-radius: 8px; border: 1px solid rgba(99, 102, 241, 0.3);">
                        <strong>🤖 Sub-Agent Enhancement</strong><br>
                        <span style="color: #94a3b8; font-size: 0.9rem;">Have specialized AI agents expand each section. Processes one section at a time so you won't lose progress if the page reloads.</span>
                    </div>
                    """, unsafe_allow_html=True)
                with col_enhance2:
                    if st.button("✨ Start Enhancement", use_container_width=True, type="primary"):
                        if st.session_state.brand_profile.get('brand_name') and any(st.session_state.brand_guidelines.values()):
                            profile = st.session_state.brand_profile
                            brand_info = {
                                'brand_name': profile.get('brand_name', ''),
                                'industry': profile.get('industry', ''),
                                'target_audience': profile.get('target_audience', ''),
                                'brand_personality': profile.get('description', '')
                            }
                            
                            # Create enhancement job
                            job_id = create_enhancement_job(db_engine, st.session_state.brand_guidelines, brand_info)
                            if job_id:
                                st.success("Enhancement job created! Click Continue to start processing sections one by one.")
                                st.rerun()
                            else:
                                st.error("Failed to create enhancement job. Make sure you're logged in.")
                        else:
                            st.warning("Generate guidelines first, then enhance with sub-agents.")
            
            # Database save
            if db_engine and st.session_state.get('current_user'):
                st.markdown("---")
                col1, col2 = st.columns([3, 1])
                with col1:
                    default_save_name = st.session_state.brand_profile.get('brand_name', '')
                    guideline_name = st.text_input("Save to database as:", value=default_save_name, placeholder="e.g., Brand Guidelines v1", key="save_guideline_name")
                with col2:
                    if st.button("💾 Save to DB", use_container_width=True):
                        if guideline_name:
                            current_guidelines = {
                                'Brand Colors': brand_colors,
                                'Typography': typography,
                                'Tone & Voice': tone_voice,
                                'Visual Style': visual_style,
                                'Logo Usage': logo_usage,
                                'Other Guidelines': other_guidelines,
                                'output_template': st.session_state.get('output_template', '')
                            }
                            profile = st.session_state.brand_profile
                            brand_info = {
                                'brand_name': profile.get('brand_name', ''),
                                'industry': profile.get('industry', ''),
                                'target_audience': profile.get('target_audience', ''),
                                'brand_personality': profile.get('description', ''),
                                'website': profile.get('website', ''),
                                'additional_context': st.session_state.brand_analysis[:2000] if st.session_state.brand_analysis else ''
                            }
                            if save_brand_guidelines(db_engine, guideline_name, current_guidelines, brand_info):
                                st.success(f"Saved '{guideline_name}'! You can load it anytime from the sidebar.")
                        else:
                            st.warning("Enter a name first.")
    
    # TAB 3: Chat (Brand Evolution)
    with tab3:
        st.markdown("### Evolve Your Brand")
        st.markdown('<p style="color: #94a3b8;">Chat with AI to morph, refine, and improve your brand identity</p>', unsafe_allow_html=True)
        
        # Check if brand is set up
        if not st.session_state.brand_profile.get('brand_name'):
            st.warning("Set up your brand first in the Brand Setup tab to start evolving it.")
        elif not st.session_state.brand_analysis:
            st.info("Analyze your brand first in the Brand tab. The AI needs to understand your current brand before suggesting improvements.")
        else:
            brand_name = st.session_state.brand_profile['brand_name']
            
            # Context summary and creativity slider
            col_info, col_creativity = st.columns([2, 1])
            
            with col_info:
                st.markdown(f"""
                <div class="agent-card">
                    <h4 style="color: #f1f5f9; margin: 0 0 0.5rem 0;">🔄 Evolving: {brand_name}</h4>
                    <p style="color: #94a3b8; margin: 0; font-size: 0.9rem;">
                        Ask me to change colors, update typography, shift tone, modernize the style, or suggest improvements!
                    </p>
                </div>
                """, unsafe_allow_html=True)
            
            with col_creativity:
                st.markdown("**🎨 Creativity Level**")
                creativity_level = st.slider(
                    "Creativity",
                    min_value=0.0,
                    max_value=2.0,
                    value=st.session_state.get('evolution_creativity', 0.7),
                    step=0.1,
                    key="creativity_slider",
                    help="Low = Safe, predictable suggestions | High = Bold, experimental ideas",
                    label_visibility="collapsed"
                )
                st.session_state['evolution_creativity'] = creativity_level
                
                creativity_labels = {
                    (0.0, 0.3): "🔒 Conservative",
                    (0.3, 0.6): "⚖️ Balanced",
                    (0.6, 1.0): "🎯 Creative",
                    (1.0, 1.5): "🚀 Bold",
                    (1.5, 2.1): "🔥 Experimental"
                }
                label = "🎯 Creative"
                for (low, high), lbl in creativity_labels.items():
                    if low <= creativity_level < high:
                        label = lbl
                        break
                st.caption(f"Mode: {label}")
            
            # Quick evolution prompts
            st.markdown("**Quick Actions:**")
            cols = st.columns(4)
            quick_prompts = [
                ("🎨 Modernize", "Make the brand more modern and contemporary while keeping its core identity"),
                ("🌈 Fresh Colors", "Suggest a refreshed color palette that feels more current and appealing"),
                ("✍️ Friendlier Tone", "Make the brand voice more friendly and approachable"),
                ("💡 Suggest Improvements", "What are the top 3 improvements you'd recommend for this brand?")
            ]
            
            for idx, (label, prompt_text) in enumerate(quick_prompts):
                with cols[idx]:
                    if st.button(label, key=f"quick_{idx}", use_container_width=True):
                        st.session_state.evolution_prompt = prompt_text
                        st.rerun()
            
            st.markdown("---")
            
            # Chat history display
            chat_container = st.container()
            
            with chat_container:
                for message in st.session_state.chat_history:
                    with st.chat_message(message["role"]):
                        st.markdown(message["content"])
            
            # Get evolution prompt from quick action or input
            default_prompt = st.session_state.get('evolution_prompt', '')
            if default_prompt:
                st.session_state.evolution_prompt = ''  # Clear after use
            
            # Chat input for evolution
            if prompt := st.chat_input("Describe how you want to evolve your brand...", key="evolution_chat"):
                # Build evolution context
                profile = st.session_state.brand_profile
                guidelines = st.session_state.brand_guidelines
                
                # Build sub-agent info for master agent
                sub_agents_info = """
**AVAILABLE SUB-AGENTS:**
You can delegate specialized analysis to these sub-agents by including [QUERY_SUBAGENT:role] in your response:

1. **Text Analysis** (role: text) - Epistemic Signal Architect
   - Capabilities: messaging analysis, linguistic patterns, tone detection, brand voice, copywriting insights
   - Use for: Analyzing messaging, taglines, copy, brand voice questions
   - Example: [QUERY_SUBAGENT:text] What tone patterns would work best for a tech startup?

2. **Visual Analysis** (role: image) - Photocognition Systems Architect
   - Capabilities: visual identity, color analysis, typography, photography style, design patterns
   - Use for: Visual identity questions, color palette suggestions, typography guidance
   - Example: [QUERY_SUBAGENT:image] What color palette trends are emerging in the wellness industry?

3. **Video Analysis** (role: video) - Aesthesis Epistemic Architect
   - Capabilities: video content, motion design, storytelling, production style, multimedia strategy
   - Use for: Video content strategy, motion design patterns, multimedia guidelines
   - Example: [QUERY_SUBAGENT:video] What video content approach would resonate with Gen Z?

When you need specialized expertise, include the query tag and I'll route your question to the appropriate sub-agent and return their response."""
                
                evolution_context = f"""
You are helping evolve the brand "{profile.get('brand_name', '')}".

**Current Brand Profile:**
- Industry: {profile.get('industry', 'Not specified')}
- Target Audience: {profile.get('target_audience', 'Not specified')}
- Description: {profile.get('description', 'Not provided')}

**Current Brand Analysis:**
{st.session_state.brand_analysis[:2000]}

**Current Guidelines:**
- Colors: {guidelines.get('Brand Colors', 'Not set')}
- Typography: {guidelines.get('Typography', 'Not set')}
- Tone & Voice: {guidelines.get('Tone & Voice', 'Not set')}
- Visual Style: {guidelines.get('Visual Style', 'Not set')}

{sub_agents_info}

The user wants to evolve/change the brand. Provide specific, actionable suggestions. When suggesting changes, be concrete with colors (hex codes), font names, specific tone adjustments, etc.

If they ask for improvements, provide numbered suggestions with clear before/after recommendations.

You can query sub-agents when you need specialized expertise for text/messaging, visual/image, or video/multimedia questions.
"""
                
                # Build messages
                messages = [{"role": "system", "content": evolution_context}]
                
                for msg in st.session_state.chat_history:
                    messages.append({"role": msg["role"], "content": msg["content"]})
                
                messages.append({"role": "user", "content": prompt})
                st.session_state.chat_history.append({"role": "user", "content": prompt})
                
                with st.chat_message("user"):
                    st.markdown(prompt)
                
                with st.chat_message("assistant"):
                    with st.spinner("Thinking about your brand evolution..."):
                        creativity = st.session_state.get('evolution_creativity', 0.7)
                        response = chat_with_agent(
                            gemini_client,
                            agent.get('system_prompt', '') + "\n\nYou are a brand evolution specialist. Help users refine and improve their brand identity with specific, actionable suggestions.",
                            messages,
                            temperature=creativity,
                            grok_client=grok_client
                        )
                        
                        # Check for sub-agent queries in the response
                        import re
                        subagent_pattern = r'\[QUERY_SUBAGENT:(\w+)\]\s*(.+?)(?=\[QUERY_SUBAGENT:|$)'
                        subagent_matches = re.findall(subagent_pattern, response, re.DOTALL)
                        
                        if subagent_matches:
                            # Execute sub-agent queries
                            storage_client = st.session_state.get('storage_client')
                            subagent_responses = []
                            
                            for role, query in subagent_matches:
                                role = role.strip().lower()
                                query = query.strip()
                                
                                if role in SUB_AGENT_REGISTRY:
                                    st.info(f"🤖 Consulting {SUB_AGENT_REGISTRY[role]['name']}...")
                                    
                                    # Build context for sub-agent
                                    context = {
                                        'brand_name': profile.get('brand_name', ''),
                                        'scraped_text': st.session_state.get('scraped_brand_data', {}),
                                        'images': st.session_state.get('inspiration_images', []),
                                        'videos': st.session_state.get('inspiration_videos', [])
                                    }
                                    
                                    result = query_sub_agent(
                                        gemini_client, 
                                        role, 
                                        query, 
                                        context=context,
                                        storage_client=storage_client
                                    )
                                    
                                    if result.get('success'):
                                        subagent_responses.append({
                                            'role': role,
                                            'name': result.get('sub_agent_name'),
                                            'response': result.get('response')
                                        })
                            
                            # If we got sub-agent responses, integrate them
                            if subagent_responses:
                                # Clean the original response of the query tags
                                clean_response = re.sub(r'\[QUERY_SUBAGENT:\w+\][^\[]*', '', response).strip()
                                
                                # Format sub-agent responses
                                subagent_section = "\n\n---\n**🤖 Sub-Agent Insights:**\n"
                                for sr in subagent_responses:
                                    subagent_section += f"\n**{sr['name']}:**\n{sr['response'][:1500]}\n"
                                
                                response = clean_response + subagent_section
                    
                    st.markdown(response)
                
                st.session_state.chat_history.append({"role": "assistant", "content": response})
            
            # Apply evolution suggestions
            if st.session_state.chat_history:
                st.markdown("---")
                col1, col2 = st.columns(2)
                
                with col1:
                    if st.button("✨ Apply Suggestions to Guidelines", use_container_width=True):
                        with st.spinner("Updating guidelines based on conversation..."):
                            # Build prompt to update guidelines
                            update_prompt = f"""
Based on our conversation about evolving the brand "{st.session_state.brand_profile.get('brand_name', '')}", 
please provide updated brand guidelines that incorporate the discussed changes.

Current guidelines:
{json.dumps(st.session_state.brand_guidelines, indent=2)}

Recent evolution discussion:
{chr(10).join([f"{m['role']}: {m['content'][:500]}" for m in st.session_state.chat_history[-6:]])}

Provide the updated guidelines in the same format as the current guidelines, incorporating the evolution suggestions we discussed.
"""
                            profile = st.session_state.brand_profile
                            brand_info = {
                                'brand_name': profile.get('brand_name', ''),
                                'industry': profile.get('industry', ''),
                                'target_audience': profile.get('target_audience', ''),
                                'brand_personality': profile.get('description', ''),
                                'additional_context': update_prompt,
                                'custom_directions': 'Incorporate the evolution suggestions from the conversation'
                            }
                            
                            updated = generate_brand_guidelines(gemini_client, brand_info)
                            if updated:
                                st.session_state.brand_guidelines = updated
                                st.success("Guidelines updated! Check the Guidelines tab to review.")
                                st.rerun()
                
                with col2:
                    if st.button("🗑️ Clear Conversation", use_container_width=True):
                        st.session_state.chat_history = []
                        st.rerun()
    

if __name__ == "__main__":
    main()
