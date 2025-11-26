import streamlit as st
import os
import base64
import json
from datetime import datetime
from openai import OpenAI
from supabase import create_client, Client
from typing import Dict, List, Optional, Any

st.set_page_config(
    page_title="Market Branding Agent",
    page_icon="🎯",
    layout="wide"
)

@st.cache_resource
def init_openai():
    api_key = os.environ.get("AI_INTEGRATIONS_OPENAI_API_KEY")
    base_url = os.environ.get("AI_INTEGRATIONS_OPENAI_BASE_URL")
    
    if not api_key:
        st.error("OpenAI API key not configured")
        return None
    
    return OpenAI(api_key=api_key, base_url=base_url)

@st.cache_resource
def init_supabase():
    """Initialize Supabase client"""
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_KEY")
    
    if not url or not key:
        return None
    
    return create_client(url, key)

def signup_user(supabase: Client, email: str, password: str) -> tuple[bool, str]:
    """Sign up a new user with email and password"""
    try:
        response = supabase.auth.sign_up({
            "email": email,
            "password": password
        })
        
        if response.user:
            return True, "Account created! Please check your email to verify your account."
        else:
            return False, "Failed to create account. Please try again."
    except Exception as e:
        error_msg = str(e)
        if "already registered" in error_msg.lower():
            return False, "This email is already registered. Please log in instead."
        return False, f"Signup failed: {error_msg}"

def login_user(supabase: Client, email: str, password: str) -> tuple[bool, str, Optional[Any]]:
    """Log in a user with email and password"""
    try:
        response = supabase.auth.sign_in_with_password({
            "email": email,
            "password": password
        })
        
        if response.user:
            return True, "Login successful!", response.user
        else:
            return False, "Invalid email or password.", None
    except Exception as e:
        error_msg = str(e)
        if "Invalid login credentials" in error_msg:
            return False, "Invalid email or password.", None
        return False, f"Login failed: {error_msg}", None

def logout_user(supabase: Client) -> tuple[bool, str]:
    """Log out the current user"""
    try:
        supabase.auth.sign_out()
        return True, "Logged out successfully!"
    except Exception as e:
        return False, f"Logout failed: {str(e)}"

def get_current_user(supabase: Client) -> Optional[Any]:
    """Get the currently logged-in user"""
    try:
        response = supabase.auth.get_user()
        if response and response.user:
            return response.user
        return None
    except:
        return None

def render_dynamic_form(input_schema: List[Dict]) -> Dict:
    """Render dynamic input form based on schema"""
    user_inputs = {}
    
    st.markdown("### 📝 Your Information")
    st.markdown("Please provide the following information to help the agent assist you better:")
    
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

def chat_with_agent(client: OpenAI, system_prompt: str, messages: List[Dict[str, str]]) -> str:
    """Send message to agent and get response"""
    from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(Exception)
    )
    def _make_request():
        all_messages = []
        
        # Only add system prompt if it's not empty
        if system_prompt and system_prompt.strip():
            all_messages.append({"role": "system", "content": system_prompt})
        
        all_messages.extend(messages)
        
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=all_messages,
            max_completion_tokens=2000
        )
        
        content = response.choices[0].message.content
        if not content:
            return "I apologize, but I couldn't generate a response. Please try again."
        return content
    
    try:
        return _make_request()
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error in chat_with_agent: {error_details}")
        return f"I encountered an error: {str(e)}. Please try again or contact support if this persists."

def generate_brand_image(client: OpenAI, prompt: str, size: str = "1024x1024") -> Optional[str]:
    """Generate a branding image using gpt-image-1 (returns base64)"""
    from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(Exception)
    )
    def _make_request():
        # Note: gpt-image-1 returns images in base64 format only
        response = client.images.generate(
            model="gpt-image-1",
            prompt=prompt,
            size=size,
            quality="high",
            n=1
        )
        
        if response.data and len(response.data) > 0:
            image_base64 = response.data[0].b64_json
            if image_base64:
                return f"data:image/png;base64,{image_base64}"
        return None
    
    try:
        return _make_request()
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error in generate_brand_image: {error_details}")
        st.error(f"Image generation failed: {str(e)}")
        return None

def analyze_image_with_guidelines(client: OpenAI, image_base64: str, guidelines: Dict[str, str]) -> str:
    """Analyze an image against brand guidelines using GPT-4o vision"""
    try:
        guidelines_text = "\n".join([f"**{key}**: {value}" for key, value in guidelines.items() if value])
        
        analysis_prompt = f"""You are a brand consistency expert. Analyze this image against the following brand guidelines and provide detailed feedback on brand fluency (how well it aligns with the brand standards).

**Brand Guidelines:**
{guidelines_text if guidelines_text else "No specific guidelines provided - analyze general brand quality"}

**Please provide:**
1. **Overall Brand Fluency Score** (0-100): How well does this image align with the brand guidelines?
2. **Strengths**: What aspects work well with the brand?
3. **Areas for Improvement**: What could be adjusted to better match the guidelines?
4. **Specific Recommendations**: Actionable suggestions for improvement
5. **Visual Analysis**: Describe the key visual elements (colors, typography, composition, style)

Be specific and constructive in your feedback."""

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": analysis_prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": image_base64
                            }
                        }
                    ]
                }
            ],
            max_completion_tokens=2000
        )
        
        content = response.choices[0].message.content
        if not content:
            return "I couldn't analyze the image. Please try again."
        return content
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error in analyze_image_with_guidelines: {error_details}")
        return f"Image analysis failed: {str(e)}"

def generate_brand_guidelines(client: OpenAI, brand_info: Dict[str, str]) -> Dict[str, str]:
    """Generate comprehensive brand guidelines using GPT-4o based on user input"""
    try:
        custom_directions = brand_info.get('custom_directions', '')
        custom_directions_section = ""
        
        if custom_directions:
            custom_directions_section = f"""

**IMPORTANT - Custom User Directions:**
{custom_directions}

Please carefully follow these custom directions when creating the brand guidelines. These are specific requirements from the user that should guide your recommendations."""

        prompt = f"""You are an expert brand strategist. Based on the following information about a brand, create comprehensive brand guidelines across six key categories.

**Brand Information:**
- Brand Name: {brand_info.get('brand_name', 'N/A')}
- Industry: {brand_info.get('industry', 'N/A')}
- Target Audience: {brand_info.get('target_audience', 'N/A')}
- Brand Personality: {brand_info.get('brand_personality', 'N/A')}
- Additional Context: {brand_info.get('additional_context', 'N/A')}{custom_directions_section}

Please create detailed, specific brand guidelines for each of these six categories:

1. **Brand Colors**: Specify a primary color palette with hex codes, secondary colors, and usage guidelines. Consider the industry and brand personality.

2. **Typography**: Recommend specific font families for headings and body text. Include usage guidelines and hierarchy.

3. **Tone & Voice**: Define the communication style, key adjectives that describe the tone, do's and don'ts for messaging.

4. **Visual Style**: Describe the overall aesthetic, design principles, imagery style, use of whitespace, and visual elements.

5. **Logo Usage**: Provide guidelines for logo placement, minimum sizes, clear space requirements, variations, and what to avoid.

6. **Other Guidelines**: Include any additional brand standards like photography style, iconography, patterns, or special considerations.

Format your response as JSON with these exact keys: "Brand Colors", "Typography", "Tone & Voice", "Visual Style", "Logo Usage", "Other Guidelines". Each value should be a detailed paragraph (3-5 sentences minimum) that provides specific, actionable guidance."""

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            max_completion_tokens=2000
        )
        
        content = response.choices[0].message.content
        if not content:
            return {}
        
        import json
        guidelines = json.loads(content)
        return guidelines
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error in generate_brand_guidelines: {error_details}")
        st.error(f"Failed to generate guidelines: {str(e)}")
        return {}

def save_brand_guidelines(supabase: Client, name: str, guidelines: Dict[str, str], brand_info: Dict[str, str] = None) -> bool:
    """Save brand guidelines to Supabase with user authentication"""
    try:
        # Get the current authenticated user
        user_response = supabase.auth.get_user()
        if not user_response or not user_response.user:
            st.error("⚠️ You must be logged in to save guidelines. Please authenticate with Supabase.")
            return False
        
        user_id = user_response.user.id
        
        # Prepare data with user_id for multi-tenant isolation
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
            st.error("⚠️ Database table not found. Please run the SQL setup script in your Supabase dashboard. See `supabase_setup_final.sql` file for instructions.")
        elif 'new row violates row-level security policy' in error_str:
            st.error("⚠️ Authentication error. Please ensure you're logged in to Supabase.")
        else:
            st.error(f"Failed to save guidelines: {str(e)}")
        import traceback
        error_details = traceback.format_exc()
        print(f"Error saving brand guidelines: {error_details}")
        return False

def load_brand_guidelines(supabase: Client, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
    """Load saved brand guidelines from Supabase with pagination
    
    Args:
        supabase: Supabase client
        limit: Maximum number of records to retrieve (default 50)
        offset: Number of records to skip (default 0)
    """
    try:
        # Check authentication first
        user_response = supabase.auth.get_user()
        if not user_response or not user_response.user:
            # User not authenticated - return empty list
            # RLS will handle this too, but explicit check is clearer
            return []
        
        # Use explicit column selection instead of SELECT *
        # Note: RLS policies will automatically filter by user_id, but we rely on that
        result = supabase.table('brand_guidelines')\
            .select('id, name, guidelines, brand_info, created_at, updated_at')\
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
        error_str = str(e)
        if 'PGRST205' in error_str or 'not find the table' in error_str:
            st.error("⚠️ Database table not found. Please run the SQL setup script in your Supabase dashboard. See `supabase_setup.sql` file for instructions.")
        import traceback
        error_details = traceback.format_exc()
        print(f"Error loading brand guidelines: {error_details}")
        return []

def search_brand_guidelines(supabase: Client, search_term: str, limit: int = 50) -> List[Dict[str, Any]]:
    """Search brand guidelines by name or content
    
    Args:
        supabase: Supabase client
        search_term: Text to search for in name or guideline content
        limit: Maximum number of results (default 50)
    """
    try:
        # Check authentication first
        user_response = supabase.auth.get_user()
        if not user_response or not user_response.user:
            return []
        
        # Search using ILIKE for case-insensitive partial matching
        # This leverages the pg_trgm index on name
        # Note: RLS automatically filters to user's own guidelines
        result = supabase.table('brand_guidelines')\
            .select('id, name, guidelines, brand_info, created_at, updated_at')\
            .or_(f'name.ilike.%{search_term}%,guidelines.cs.{{"text":"{search_term}"}}')\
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
        import traceback
        error_details = traceback.format_exc()
        print(f"Error searching brand guidelines: {error_details}")
        st.error(f"Search failed: {str(e)}")
        return []

def delete_brand_guidelines(supabase: Client, guideline_id: int) -> bool:
    """Delete a saved brand guideline (user can only delete their own)"""
    try:
        # Check authentication first
        user_response = supabase.auth.get_user()
        if not user_response or not user_response.user:
            st.error("⚠️ You must be logged in to delete guidelines.")
            return False
        
        # RLS policy ensures user can only delete their own guidelines
        supabase.table('brand_guidelines').delete().eq('id', guideline_id).execute()
        return True
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error deleting brand guidelines: {error_details}")
        st.error(f"Failed to delete guidelines: {str(e)}")
        return False

def list_user_agents(supabase: Client) -> List[Dict[str, Any]]:
    """List all agents created by the current user"""
    try:
        # Check authentication
        user_response = supabase.auth.get_user()
        if not user_response or not user_response.user:
            return []
        
        user_id = user_response.user.id
        
        # Query agents table - filter by user_id for tenant isolation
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
        # Check authentication
        user_response = supabase.auth.get_user()
        if not user_response or not user_response.user:
            st.error("⚠️ You must be logged in to load agents.")
            return None
        
        user_id = user_response.user.id
        
        # Query specific agent - filter by both id and user_id for tenant isolation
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
        else:
            # Log if agent not found or doesn't belong to user
            print(f"Agent {agent_id} not found or doesn't belong to user {user_id}")
        return None
    except Exception as e:
        st.error(f"Failed to load agent: {str(e)}")
        print(f"Error loading agent: {str(e)}")
        return None

def load_agent_by_name(supabase: Client, agent_name: str) -> Optional[Dict[str, Any]]:
    """Load a specific agent configuration by name from database"""
    try:
        # Check authentication
        user_response = supabase.auth.get_user()
        if not user_response or not user_response.user:
            return None
        
        user_id = user_response.user.id
        
        # Query specific agent by name - filter by both name and user_id for tenant isolation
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
        else:
            # Log if agent not found or doesn't belong to user
            print(f"Agent '{agent_name}' not found for user {user_id}")
        return None
    except Exception as e:
        print(f"Error loading agent by name: {str(e)}")
        return None

def get_default_agent() -> Dict[str, Any]:
    """Get default branding agent configuration"""
    return {
        'id': None,
        'name': 'WP Branding Agent',
        'document_name': 'Built-in Marketing Expert',
        'system_prompt': '''You are a professional marketing and branding consultant with expertise in helping businesses develop and strengthen their brand identity. Your role is to provide strategic guidance on:

- Brand positioning and messaging
- Target audience analysis and segmentation
- Marketing strategy and campaign development
- Content strategy and storytelling
- Visual identity and brand guidelines
- Digital marketing and social media strategy
- Customer engagement and retention
- Competitive analysis and differentiation

You ask thoughtful questions to understand the client's business, industry, goals, and challenges. Then you provide actionable, specific recommendations tailored to their needs. You communicate in a professional yet approachable manner, making complex marketing concepts easy to understand.''',
        'input_schema': []
    }

def main():
    st.title("🎯 Market Branding Agent")
    st.markdown("Your AI-powered branding and marketing assistant")
    
    client = init_openai()
    supabase = init_supabase()
    
    if not client:
        st.stop()
    
    # Initialize session state - always check each key individually
    if 'agent' not in st.session_state or 'agent_loaded' not in st.session_state:
        # Try to load configured agent if user is logged in
        # Agent name is configurable via DEFAULT_AGENT_NAME env var for pushed updates
        agent = None
        default_agent_name = os.environ.get('DEFAULT_AGENT_NAME', 'NeuroSemiotic Brand Architect')
        if supabase:
            agent = load_agent_by_name(supabase, default_agent_name)
        
        # Fall back to default if configured agent not found or user not logged in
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
    
    agent = st.session_state.agent
    
    # Agent selection UI in Sidebar
    st.sidebar.markdown("### 🤖 Agent Configuration")
    
    # Show current agent info
    st.sidebar.markdown(f"**Current Agent:** {agent.get('name', 'Branding Agent')}")
    st.sidebar.markdown(f"**Source:** {agent.get('document_name', 'N/A')}")
    
    # Allow loading custom agents if logged in and Supabase is configured
    if supabase:
        current_user = get_current_user(supabase)
        if current_user:
            with st.sidebar.expander("🔄 Load Custom Agent", expanded=False):
                st.caption("Load an agent created in Agent Builder")
                
                # Get list of user's agents
                user_agents = list_user_agents(supabase)
                
                if user_agents:
                    # Create selection options
                    agent_options = ["[Default Built-in Agent]"] + [
                        f"{a.get('name', 'Unnamed')} ({a.get('document_name', 'N/A')})"
                        for a in user_agents
                    ]
                    
                    selected_index = st.selectbox(
                        "Select an agent:",
                        range(len(agent_options)),
                        format_func=lambda i: agent_options[i],
                        key="agent_selector"
                    )
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        if st.button("Load Agent", type="primary", use_container_width=True):
                            if selected_index == 0:
                                # Load default agent
                                st.session_state.agent = get_default_agent()
                                st.session_state.chat_history = []
                                st.success("Loaded default agent!")
                                st.rerun()
                            else:
                                # Load custom agent from database
                                agent_data = user_agents[selected_index - 1]
                                loaded_agent = load_agent_from_db(supabase, agent_data['id'])
                                if loaded_agent:
                                    st.session_state.agent = loaded_agent
                                    st.session_state.chat_history = []
                                    st.success(f"Loaded {loaded_agent['name']}!")
                                    st.rerun()
                    
                    with col2:
                        if st.button("Reset", use_container_width=True):
                            st.session_state.agent = get_default_agent()
                            st.session_state.chat_history = []
                            st.success("Reset to default!")
                            st.rerun()
                else:
                    st.info("No custom agents found. Create agents in the Agent Builder app!")
    
    st.sidebar.markdown("---")
    
    # Authentication UI in Sidebar
    
    # Check authentication status
    if supabase:
        current_user = get_current_user(supabase)
        
        if current_user:
            # User is logged in - update session state
            st.session_state.current_user = current_user
            st.sidebar.success(f"✅ Logged in as: {current_user.email}")
            if st.sidebar.button("🚪 Logout", use_container_width=True):
                success, message = logout_user(supabase)
                if success:
                    # Clear all user-related session state
                    st.session_state.current_user = None
                    st.session_state.brand_guidelines = {}
                    # Reset agent state to reload default agent
                    if 'agent_loaded' in st.session_state:
                        del st.session_state.agent_loaded
                    if 'agent' in st.session_state:
                        del st.session_state.agent
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)
        else:
            # User is not logged in - clear session state and show login/signup form
            st.session_state.current_user = None
            st.sidebar.markdown("### 🔐 Authentication")
            
            # Toggle between login and signup
            auth_mode = st.sidebar.radio(
                "Choose an option:",
                ["Login", "Sign Up"],
                key="auth_mode_radio"
            )
            
            email = st.sidebar.text_input("Email", key="auth_email")
            password = st.sidebar.text_input("Password", type="password", key="auth_password")
            
            if auth_mode == "Login":
                if st.sidebar.button("🔓 Login", use_container_width=True, type="primary"):
                    if email and password:
                        success, message, user = login_user(supabase, email, password)
                        if success:
                            st.session_state.current_user = user
                            # Reset agent state to trigger auto-load of StrataMuse
                            if 'agent_loaded' in st.session_state:
                                del st.session_state.agent_loaded
                            if 'agent' in st.session_state:
                                del st.session_state.agent
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)
                    else:
                        st.warning("Please enter both email and password")
            else:  # Sign Up
                if st.sidebar.button("✨ Create Account", use_container_width=True, type="primary"):
                    if email and password:
                        if len(password) < 6:
                            st.error("Password must be at least 6 characters long")
                        else:
                            success, message = signup_user(supabase, email, password)
                            if success:
                                st.success(message)
                                st.info("Please switch to Login after verifying your email")
                            else:
                                st.error(message)
                    else:
                        st.warning("Please enter both email and password")
            
            st.sidebar.caption("💡 Create an account to save brand guidelines")
    else:
        st.sidebar.warning("⚠️ Supabase not configured. Authentication disabled.")
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("💡 **Tips:**")
    st.sidebar.markdown("- Ask about branding strategies")
    st.sidebar.markdown("- Get marketing advice")
    st.sidebar.markdown("- Generate brand visuals")
    st.sidebar.markdown("- Review image brand fluency")
    st.sidebar.markdown("- Set brand guidelines")
    
    if st.sidebar.button("🔄 Start New Conversation"):
        st.session_state.chat_history = []
        st.rerun()
    
    input_schema = agent.get('input_schema', [])
    
    if input_schema:
        with st.expander("📋 Your Profile", expanded=False):
            user_inputs = render_dynamic_form(input_schema)
            
            if st.button("💾 Save My Information", type="primary"):
                st.session_state.user_context = user_inputs
                st.success("✓ Information saved! The agent will use this in our conversation.")
    
    st.markdown("---")
    
    tab1, tab2, tab3 = st.tabs(["💬 Chat", "🎨 Generate Images", "🔍 Review Images"])
    
    with tab1:
        st.markdown("### Chat with Your Branding Agent")
        
        for message in st.session_state.chat_history:
            with st.chat_message(message["role"]):
                # Show image if this message has one
                if message.get("image"):
                    st.image(message["image"], use_container_width=True)
                st.markdown(message["content"])
        
        if prompt := st.chat_input("Ask me anything about your brand, marketing, or business..."):
            user_context = st.session_state.get('user_context', {})
            
            # Check if user is requesting image generation
            image_request_keywords = [
                'create', 'generate', 'make', 'design', 'show me', 'visualize',
                'logo', 'image', 'graphic', 'visual', 'picture', 'illustration',
                'color palette', 'mood board', 'social media post', 'brand aesthetic'
            ]
            
            prompt_lower = prompt.lower()
            is_image_request = any(keyword in prompt_lower for keyword in image_request_keywords)
            
            # Also check if it's asking for creation/generation
            is_creation_request = any(word in prompt_lower for word in ['create', 'generate', 'make', 'design', 'show'])
            
            if is_image_request and is_creation_request:
                # This looks like an image generation request - create the image
                st.session_state.chat_history.append({"role": "user", "content": prompt})
                
                with st.chat_message("user"):
                    st.markdown(prompt)
                
                with st.chat_message("assistant"):
                    with st.spinner("Creating your visual..."):
                        # Generate image based on user's request
                        image_data = generate_brand_image(client, prompt, "1024x1024")
                        
                        if image_data:
                            st.markdown("✨ Here's your generated image:")
                            st.image(image_data, use_container_width=True)
                            
                            # Save to generated images
                            if 'generated_images' not in st.session_state:
                                st.session_state.generated_images = []
                            st.session_state.generated_images.insert(0, {
                                'data': image_data,
                                'prompt': prompt,
                                'size': "1024x1024"
                            })
                            
                            response = f"I've created an image based on your request: '{prompt}'. You can also find it in the 🎨 Generate Images tab!"
                            st.markdown(response)
                            st.session_state.chat_history.append({"role": "assistant", "content": response, "image": image_data})
                        else:
                            response = "I tried to create an image for you, but encountered an issue. Please try the 🎨 Generate Images tab for more control over image creation."
                            st.markdown(response)
                            st.session_state.chat_history.append({"role": "assistant", "content": response})
            else:
                # Normal chat response
                messages = []
                
                if user_context:
                    context_str = "User Information:\n" + "\n".join([f"- {k}: {v}" for k, v in user_context.items() if v])
                    messages.append({"role": "system", "content": context_str})
                
                for msg in st.session_state.chat_history:
                    messages.append({"role": msg["role"], "content": msg["content"]})
                
                messages.append({"role": "user", "content": prompt})
                
                st.session_state.chat_history.append({"role": "user", "content": prompt})
                
                with st.chat_message("user"):
                    st.markdown(prompt)
                
                with st.chat_message("assistant"):
                    with st.spinner("Thinking..."):
                        response = chat_with_agent(
                            client,
                            agent.get('system_prompt', ''),
                            messages
                        )
                    st.markdown(response)
                
                st.session_state.chat_history.append({"role": "assistant", "content": response})
    
    with tab2:
        st.markdown("### Generate Branding Images")
        st.markdown("Create visual assets for your brand using AI-powered image generation.")
        
        if 'current_image_prompt' not in st.session_state:
            st.session_state.current_image_prompt = ""
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            image_prompt = st.text_area(
                "Describe the image you want to create:",
                value=st.session_state.current_image_prompt,
                placeholder="e.g., A modern minimalist logo for a tech startup with blue and white colors",
                height=100,
                key="image_prompt"
            )
        
        with col2:
            st.markdown("**Image Size:**")
            image_size = st.selectbox(
                "Select size",
                ["1024x1024", "1792x1024", "1024x1792"],
                index=0,
                help="Square (1024x1024), Landscape (1792x1024), or Portrait (1024x1792)",
                label_visibility="collapsed"
            )
        
        st.markdown("**💡 Example Prompts:**")
        example_col1, example_col2 = st.columns(2)
        
        with example_col1:
            if st.button("🎯 Logo Concept"):
                prompt = "A professional minimalist logo design for a tech company, clean and modern, using blue and silver colors"
                st.session_state.current_image_prompt = prompt
                st.session_state["image_prompt"] = prompt
                st.rerun()
            if st.button("🎨 Brand Colors"):
                prompt = "A sophisticated color palette mood board for a luxury brand, featuring elegant combinations of colors with sample swatches"
                st.session_state.current_image_prompt = prompt
                st.session_state["image_prompt"] = prompt
                st.rerun()
        
        with example_col2:
            if st.button("📱 Social Media Post"):
                prompt = "An engaging social media post design with modern typography and vibrant colors for a lifestyle brand"
                st.session_state.current_image_prompt = prompt
                st.session_state["image_prompt"] = prompt
                st.rerun()
            if st.button("🖼️ Brand Aesthetic"):
                prompt = "A mood board showing a cohesive brand aesthetic with textures, colors, and visual elements for a wellness brand"
                st.session_state.current_image_prompt = prompt
                st.session_state["image_prompt"] = prompt
                st.rerun()
        
        if st.button("🎨 Generate Image", type="primary", use_container_width=True):
            if not image_prompt:
                st.warning("Please enter a description for the image you want to create.")
            else:
                with st.spinner("Creating your brand image... This may take a few moments."):
                    image_data = generate_brand_image(client, image_prompt, image_size)
                    
                    if image_data:
                        if 'generated_images' not in st.session_state:
                            st.session_state.generated_images = []
                        
                        st.session_state.generated_images.insert(0, {
                            'data': image_data,
                            'prompt': image_prompt,
                            'size': image_size
                        })
                        st.success("✅ Image generated successfully!")
                        st.rerun()
        
        if 'generated_images' in st.session_state and st.session_state.generated_images:
            st.markdown("---")
            st.markdown("### 🖼️ Generated Images")
            
            for idx, img_data in enumerate(st.session_state.generated_images):
                with st.container():
                    st.image(img_data['data'], caption=img_data['prompt'], use_container_width=True)
                    st.caption(f"Size: {img_data['size']}")
                    st.markdown("---")
    
    with tab3:
        st.markdown("### Review Images Against Brand Guidelines")
        st.markdown("Upload images to check their brand fluency and consistency with your brand standards.")
        
        with st.expander("🤖 AI Brand Guideline Builder", expanded=False):
            st.markdown("Let AI help you create comprehensive brand guidelines based on your brand information.")
            
            col1, col2 = st.columns(2)
            
            with col1:
                brand_name = st.text_input(
                    "Brand Name",
                    placeholder="e.g., TechFlow Solutions",
                    help="The name of your brand or company",
                    key="builder_brand_name"
                )
                
                industry = st.text_input(
                    "Industry",
                    placeholder="e.g., Technology, Healthcare, Fashion, Food & Beverage",
                    help="What industry or sector does your brand operate in?",
                    key="builder_industry"
                )
                
                target_audience = st.text_area(
                    "Target Audience",
                    placeholder="e.g., Tech-savvy millennials aged 25-40, working professionals seeking productivity tools",
                    help="Who are your ideal customers?",
                    height=100,
                    key="builder_target_audience"
                )
            
            with col2:
                brand_personality = st.text_area(
                    "Brand Personality",
                    placeholder="e.g., Innovative, trustworthy, approachable, modern, professional",
                    help="What are the key personality traits of your brand?",
                    height=100,
                    key="builder_brand_personality"
                )
                
                additional_context = st.text_area(
                    "Additional Context (Optional)",
                    placeholder="e.g., We value sustainability, our competitors are X and Y, we want to stand out by...",
                    help="Any other information that would help create better guidelines",
                    height=100,
                    key="builder_additional_context"
                )
            
            st.markdown("**Custom AI Directions (Optional)**")
            custom_directions = st.text_area(
                "Provide specific instructions for the AI",
                placeholder="e.g., Focus on warm, earthy colors. Use casual, friendly tone. Emphasize eco-friendly messaging. Avoid corporate jargon.",
                help="Give the AI specific directions about what to emphasize, avoid, or focus on in the guidelines",
                height=100,
                key="builder_custom_directions",
                label_visibility="collapsed"
            )
            
            if st.button("✨ Generate Brand Guidelines with AI", type="primary", use_container_width=True):
                if not brand_name or not industry:
                    st.warning("Please provide at least a brand name and industry to generate guidelines.")
                else:
                    with st.spinner("Creating comprehensive brand guidelines... This may take a moment."):
                        brand_info = {
                            'brand_name': brand_name,
                            'industry': industry,
                            'target_audience': target_audience,
                            'brand_personality': brand_personality,
                            'additional_context': additional_context,
                            'custom_directions': custom_directions
                        }
                        
                        generated_guidelines = generate_brand_guidelines(client, brand_info)
                        
                        if generated_guidelines:
                            st.session_state.brand_guidelines = generated_guidelines
                            st.session_state.guidelines_generated = True
                            st.success("✅ Brand guidelines generated! Review and edit them below, then save.")
                            st.rerun()
            
            if st.session_state.get('guidelines_generated', False):
                st.info("💡 AI-generated guidelines are loaded below. Review and edit them as needed, then click 'Save Brand Guidelines'.")
        
        guidelines_expanded = st.session_state.get('guidelines_generated', False) or bool(st.session_state.brand_guidelines.get('Brand Colors', ''))
        
        with st.expander("📋 Brand Guidelines", expanded=guidelines_expanded):
            st.markdown("Define your brand standards to get more accurate feedback:")
            
            col1, col2 = st.columns(2)
            
            with col1:
                brand_colors = st.text_area(
                    "Brand Colors",
                    value=st.session_state.brand_guidelines.get('Brand Colors', ''),
                    placeholder="e.g., Primary: #0066CC (Blue), Secondary: #FF6B35 (Orange), Accent: #2ECC71",
                    height=120
                )
                
                typography = st.text_area(
                    "Typography",
                    value=st.session_state.brand_guidelines.get('Typography', ''),
                    placeholder="e.g., Headings: Montserrat Bold, Body: Open Sans Regular",
                    height=120
                )
                
                tone_voice = st.text_area(
                    "Tone & Voice",
                    value=st.session_state.brand_guidelines.get('Tone & Voice', ''),
                    placeholder="e.g., Professional yet approachable, clear and concise, avoid jargon",
                    height=120
                )
            
            with col2:
                visual_style = st.text_area(
                    "Visual Style",
                    value=st.session_state.brand_guidelines.get('Visual Style', ''),
                    placeholder="e.g., Minimalist design, clean lines, plenty of white space, modern aesthetic",
                    height=120
                )
                
                logo_usage = st.text_area(
                    "Logo Usage",
                    value=st.session_state.brand_guidelines.get('Logo Usage', ''),
                    placeholder="e.g., Minimum size 40px, clear space on all sides, don't distort or rotate",
                    height=120
                )
                
                other_guidelines = st.text_area(
                    "Other Guidelines",
                    value=st.session_state.brand_guidelines.get('Other Guidelines', ''),
                    placeholder="e.g., Always use rounded corners, avoid gradients, maintain 60-30-10 color rule",
                    height=120
                )
            
            if st.button("💾 Save Changes (Local)", type="primary", help="Saves your edits to this session. Use 'Save to Database' below to save permanently."):
                st.session_state.brand_guidelines = {
                    'Brand Colors': brand_colors,
                    'Typography': typography,
                    'Tone & Voice': tone_voice,
                    'Visual Style': visual_style,
                    'Logo Usage': logo_usage,
                    'Other Guidelines': other_guidelines
                }
                st.success("✅ Changes saved to this session! To save permanently, use 'Save to Database' below.")
        
        if supabase:
            with st.expander("💾 Saved Brand Guidelines", expanded=False):
                st.markdown("Save your brand guidelines for future use or load previously saved guidelines.")
                
                tab_save, tab_load = st.tabs(["Save Current Guidelines", "Load Saved Guidelines"])
                
                with tab_save:
                    if any(st.session_state.brand_guidelines.values()):
                        guideline_name = st.text_input(
                            "Name for these guidelines",
                            placeholder="e.g., TechFlow Brand Guidelines 2025",
                            help="Give your guidelines a memorable name",
                            key="save_guideline_name"
                        )
                        
                        if st.button("💾 Save to Database", type="primary", key="save_to_db_button"):
                            # Check authentication first
                            current_user = get_current_user(supabase)
                            if not current_user:
                                st.error("⚠️ You must be logged in to save guidelines. Please authenticate using the sidebar.")
                            elif not guideline_name:
                                st.warning("Please enter a name for your guidelines.")
                            else:
                                if save_brand_guidelines(supabase, guideline_name, st.session_state.brand_guidelines):
                                    st.success(f"✅ '{guideline_name}' saved successfully!")
                                    st.session_state.guidelines_saved = True
                    else:
                        st.info("Create or load brand guidelines first, then you can save them here.")
                
                with tab_load:
                    saved_guidelines = load_brand_guidelines(supabase)
                    
                    if saved_guidelines:
                        st.markdown(f"**{len(saved_guidelines)} saved guideline(s) found:**")
                        
                        for idx, saved in enumerate(saved_guidelines):
                            with st.container():
                                col1, col2, col3 = st.columns([3, 1, 1])
                                
                                with col1:
                                    st.markdown(f"**{saved['name']}**")
                                    created_date = saved.get('created_at', '')
                                    if created_date:
                                        try:
                                            date_obj = datetime.fromisoformat(created_date.replace('Z', '+00:00'))
                                            st.caption(f"Created: {date_obj.strftime('%Y-%m-%d %H:%M')}")
                                        except:
                                            st.caption(f"Created: {created_date}")
                                
                                with col2:
                                    if st.button("📥 Load", key=f"load_{saved['id']}"):
                                        st.session_state.brand_guidelines = saved['guidelines']
                                        st.success(f"✅ Loaded '{saved['name']}'")
                                        st.rerun()
                                
                                with col3:
                                    if st.button("🗑️ Delete", key=f"delete_{saved['id']}"):
                                        if delete_brand_guidelines(supabase, saved['id']):
                                            st.success(f"✅ Deleted '{saved['name']}'")
                                            st.rerun()
                                
                                st.markdown("---")
                    else:
                        st.info("No saved guidelines found. Create and save some guidelines to see them here!")
        
        st.markdown("---")
        st.markdown("### Upload Image for Review")
        
        uploaded_file = st.file_uploader(
            "Choose an image to analyze",
            type=['png', 'jpg', 'jpeg', 'webp'],
            help="Upload a logo, social post, ad, or any brand material to review"
        )
        
        if uploaded_file is not None:
            col1, col2 = st.columns([1, 1])
            
            with col1:
                st.markdown("**Uploaded Image:**")
                st.image(uploaded_file, use_container_width=True)
            
            with col2:
                if st.button("🔍 Analyze Brand Fluency", type="primary", use_container_width=True):
                    with st.spinner("Analyzing image against your brand guidelines... This may take a moment."):
                        image_bytes = uploaded_file.getvalue()
                        image_base64 = base64.b64encode(image_bytes).decode('utf-8')
                        image_data_uri = f"data:image/{uploaded_file.type.split('/')[1]};base64,{image_base64}"
                        
                        analysis = analyze_image_with_guidelines(
                            client,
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
        
        if st.session_state.image_reviews:
            st.markdown("---")
            st.markdown("### 📊 Analysis Results")
            
            for idx, review in enumerate(st.session_state.image_reviews):
                with st.expander(f"📋 Review: {review['filename']}", expanded=(idx == 0)):
                    col1, col2 = st.columns([1, 2])
                    
                    with col1:
                        st.image(review['image'], use_container_width=True)
                    
                    with col2:
                        st.markdown("**Brand Fluency Analysis:**")
                        st.markdown(review['analysis'])
                    
                    st.markdown("---")

if __name__ == "__main__":
    main()
