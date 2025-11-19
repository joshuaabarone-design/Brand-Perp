import streamlit as st
import os
import json
import io
from datetime import datetime
from docx import Document
from supabase import create_client
from typing import Optional
try:
    from supabase import Client
except ImportError:
    Client = None
from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception

st.set_page_config(
    page_title="GPT Agent Builder",
    page_icon="🤖",
    layout="wide"
)

AI_INTEGRATIONS_OPENAI_API_KEY = os.environ.get("AI_INTEGRATIONS_OPENAI_API_KEY")
AI_INTEGRATIONS_OPENAI_BASE_URL = os.environ.get("AI_INTEGRATIONS_OPENAI_BASE_URL")

# the newest OpenAI model is "gpt-5" which was released August 7, 2025.
# do not change this unless explicitly requested by the user
openai = OpenAI(
    api_key=AI_INTEGRATIONS_OPENAI_API_KEY,
    base_url=AI_INTEGRATIONS_OPENAI_BASE_URL
)

def is_rate_limit_error(exception: BaseException) -> bool:
    """Check if the exception is a rate limit or quota violation error."""
    error_msg = str(exception)
    return (
        "429" in error_msg
        or "RATELIMIT_EXCEEDED" in error_msg
        or "quota" in error_msg.lower()
        or "rate limit" in error_msg.lower()
    )

@retry(
    stop=stop_after_attempt(7),
    wait=wait_exponential(multiplier=1, min=2, max=128),
    retry=retry_if_exception(is_rate_limit_error),
    reraise=True
)
def call_openai(messages, response_format=None):
    """Call OpenAI API with retry logic and error handling."""
    # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
    # do not change this unless explicitly requested by the user
    try:
        params = {
            "model": "gpt-5",
            "messages": messages
        }
        if response_format:
            params["response_format"] = response_format
        
        response = openai.chat.completions.create(**params)
        
        if not response or not response.choices:
            raise ValueError("Empty response from OpenAI API")
        
        return response.choices[0].message.content or ""
    
    except Exception as e:
        error_msg = f"OpenAI API Error: {str(e)}"
        st.error(error_msg)
        raise

def init_supabase():
    """Initialize Supabase client."""
    supabase_url = os.environ.get('SUPABASE_URL') or st.session_state.get('supabase_url', '')
    supabase_key = os.environ.get('SUPABASE_KEY') or st.session_state.get('supabase_key', '')
    
    if not supabase_url or not supabase_key:
        return None
    
    try:
        return create_client(supabase_url, supabase_key)
    except Exception as e:
        st.error(f"Failed to connect to Supabase: {str(e)}")
        return None

def list_word_documents(supabase, bucket_name: str):
    """List all Word documents in Supabase storage bucket."""
    try:
        response = supabase.storage.from_(bucket_name).list()
        
        if hasattr(response, 'error') and response.error:
            st.error(f"Supabase storage error: {response.error}")
            return []
        
        files = response if isinstance(response, list) else (response.data if hasattr(response, 'data') else [])
        
        word_files = []
        for f in files:
            file_name = None
            if isinstance(f, dict):
                file_name = f.get('name', '')
            elif hasattr(f, 'name'):
                file_name = f.name
            
            if file_name and file_name.endswith(('.docx', '.doc')):
                if isinstance(f, dict):
                    word_files.append(f)
                else:
                    word_files.append({'name': file_name, 'id': getattr(f, 'id', file_name)})
        
        return word_files
    except Exception as e:
        st.error(f"Error listing files: {str(e)}")
        return []

def download_word_document(supabase, bucket_name: str, file_name: str):
    """Download a Word document from Supabase storage."""
    try:
        response = supabase.storage.from_(bucket_name).download(file_name)
        
        if hasattr(response, 'error') and response.error:
            st.error(f"Supabase download error: {response.error}")
            return None
        
        file_bytes = None
        if isinstance(response, bytes):
            file_bytes = response
        elif hasattr(response, 'content'):
            file_bytes = response.content
        elif hasattr(response, 'data'):
            file_bytes = response.data
        
        if file_bytes is None:
            st.error("Failed to extract file content from Supabase response")
            return None
        
        return file_bytes
    except Exception as e:
        st.error(f"Error downloading file: {str(e)}")
        return None

def extract_text_from_docx(file_bytes):
    """Extract text content from Word document."""
    try:
        doc = Document(io.BytesIO(file_bytes))
        
        full_text = []
        for para in doc.paragraphs:
            if para.text.strip():
                full_text.append(para.text)
        
        tables_text = []
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text.strip() for cell in row.cells]
                tables_text.append(" | ".join(row_text))
        
        content = {
            "paragraphs": full_text,
            "tables": tables_text,
            "full_text": "\n".join(full_text)
        }
        
        return content
    except Exception as e:
        st.error(f"Error extracting text from document: {str(e)}")
        return None

def analyze_document_for_agent(document_text: str, document_name: str):
    """Use GPT to analyze document and extract agent configuration."""
    try:
        with st.spinner("Analyzing document with GPT..."):
            prompt = f"""You are analyzing a document to create an AI agent configuration. 
            
Document Name: {document_name}

Document Content:
{document_text}

Please analyze this document and extract the following information to create an AI agent:

1. **Agent Purpose**: What is the main purpose or role this agent should fulfill based on the document?
2. **Key Knowledge**: What are the most important facts, data, or information the agent should know?
3. **Instructions**: What instructions or guidelines should the agent follow?
4. **Tone and Style**: What tone or communication style should the agent use?
5. **Source Citations**: List any specific sources, references, or citations mentioned in the document that the agent should be aware of.
6. **Capabilities**: What specific tasks or questions should this agent be able to handle?

Provide your analysis in a structured format with clear sections."""

            messages = [{"role": "user", "content": prompt}]
            analysis = call_openai(messages)
            return analysis
    except Exception as e:
        st.error(f"Failed to analyze document: {str(e)}")
        return None

def create_agent_from_analysis(analysis: str, document_text: str):
    """Create an agent system prompt based on the analysis."""
    try:
        with st.spinner("Creating agent configuration..."):
            prompt = f"""Based on this document analysis, create a comprehensive system prompt for an AI agent.

Analysis:
{analysis}

Original Document Content (for reference):
{document_text[:3000]}...

Create a detailed system prompt that:
1. Defines the agent's role and purpose
2. Includes all key knowledge from the document
3. Provides clear instructions for the agent's behavior
4. Specifies the appropriate tone and style
5. References source materials appropriately
6. Lists the agent's capabilities

Format the system prompt as a complete, ready-to-use instruction that can be given to an AI model."""

            messages = [{"role": "user", "content": prompt}]
            system_prompt = call_openai(messages)
            return system_prompt
    except Exception as e:
        st.error(f"Failed to create agent: {str(e)}")
        return None

def design_user_inputs(system_prompt: str, analysis: str):
    """Use GPT to design what inputs the agent needs from users."""
    try:
        with st.spinner("Designing user input fields..."):
            prompt = f"""Based on this agent's system prompt and analysis, determine what information the agent needs from users to function effectively.

Agent System Prompt:
{system_prompt[:2000]}

Agent Analysis:
{analysis[:1000]}

Design a schema for user inputs that this agent needs. For each input field, specify:
1. field_name: A unique identifier (lowercase, underscores)
2. label: User-friendly label for the input
3. type: One of: text, textarea, number, select, date, checkbox
4. required: true or false
5. description: What this input is for
6. options: (only for select type) List of options
7. default: Default value if applicable

Return ONLY a valid JSON array of input field objects. Example:
[
  {{"field_name": "company_name", "label": "Company Name", "type": "text", "required": true, "description": "The name of your company"}},
  {{"field_name": "industry", "label": "Industry", "type": "select", "required": true, "description": "Your business industry", "options": ["Technology", "Healthcare", "Finance", "Other"]}}
]

Important: Return ONLY the JSON array, no additional text."""

            messages = [{"role": "user", "content": prompt}]
            response = call_openai(messages, response_format={"type": "json_object"})
            
            try:
                if response.strip().startswith('['):
                    input_schema = json.loads(response)
                else:
                    parsed = json.loads(response)
                    input_schema = parsed.get('inputs', parsed.get('fields', parsed.get('input_schema', parsed.get('data', []))))
                
                if not isinstance(input_schema, list):
                    st.warning("Input schema is not a list, returning empty schema")
                    return []
                
                return input_schema
            except json.JSONDecodeError as e:
                st.error(f"Failed to parse input schema: {str(e)}")
                return []
    except Exception as e:
        st.error(f"Failed to design inputs: {str(e)}")
        return []

def render_dynamic_form(input_schema):
    """Render a dynamic form based on the input schema and return user inputs."""
    user_inputs = {}
    
    if not input_schema:
        return user_inputs
    
    st.subheader("📝 Required Information")
    st.markdown("Please provide the following information for the agent:")
    
    for field in input_schema:
        field_name = field.get('field_name', '')
        label = field.get('label', field_name)
        field_type = field.get('type', 'text')
        required = field.get('required', False)
        description = field.get('description', '')
        default = field.get('default', None)
        
        label_text = f"{label} {'*' if required else ''}"
        
        if field_type == 'text':
            user_inputs[field_name] = st.text_input(label_text, value=default or '', help=description)
        elif field_type == 'textarea':
            user_inputs[field_name] = st.text_area(label_text, value=default or '', help=description)
        elif field_type == 'number':
            user_inputs[field_name] = st.number_input(label_text, value=default or 0, help=description)
        elif field_type == 'select':
            options = field.get('options', [])
            if options:
                user_inputs[field_name] = st.selectbox(label_text, options=options, help=description)
            else:
                st.warning(f"Field '{label}' is a select type but has no options. Using text input instead.")
                user_inputs[field_name] = st.text_input(label_text, value=default or '', help=description)
        elif field_type == 'date':
            user_inputs[field_name] = st.date_input(label_text, help=description)
        elif field_type == 'checkbox':
            user_inputs[field_name] = st.checkbox(label_text, value=default or False, help=description)
        else:
            user_inputs[field_name] = st.text_input(label_text, value=default or '', help=description)
    
    return user_inputs

def save_agent_to_supabase(supabase, table_name: str, agent_data: dict):
    """Save agent configuration to Supabase database."""
    try:
        result = supabase.table(table_name).insert(agent_data).execute()
        return result
    except Exception as e:
        st.error(f"Error saving to database: {str(e)}")
        return None

def test_agent(system_prompt: str, user_question: str):
    """Test the created agent with a sample question."""
    try:
        with st.spinner("Testing agent..."):
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_question}
            ]
            response = call_openai(messages)
            return response
    except Exception as e:
        st.error(f"Error testing agent: {str(e)}")
        return None

def main():
    st.title("🤖 GPT Agent Builder")
    st.markdown("Create AI agents from Word documents stored in Supabase")
    
    if 'supabase_url' not in st.session_state:
        st.session_state.supabase_url = ''
    if 'supabase_key' not in st.session_state:
        st.session_state.supabase_key = ''
    if 'agent_data' not in st.session_state:
        st.session_state.agent_data = None
    
    with st.sidebar:
        st.header("Supabase Configuration")
        
        supabase_url = st.text_input(
            "Supabase URL",
            value=st.session_state.supabase_url,
            type="default",
            help="Your Supabase project URL"
        )
        
        supabase_key = st.text_input(
            "Supabase API Key",
            value=st.session_state.supabase_key,
            type="password",
            help="Your Supabase anon/service key"
        )
        
        if st.button("Connect to Supabase"):
            st.session_state.supabase_url = supabase_url
            st.session_state.supabase_key = supabase_key
            supabase = init_supabase()
            if supabase:
                st.success("Connected to Supabase!")
        
        st.divider()
        
        bucket_name = st.text_input(
            "Storage Bucket Name",
            value="BrandPerp Agent",
            help="Name of the Supabase storage bucket containing Word documents"
        )
        
        table_name = st.text_input(
            "Database Table Name",
            value="agents",
            help="Name of the table to store agent configurations"
        )
    
    supabase = init_supabase()
    
    if not supabase:
        st.info("👈 Please configure your Supabase credentials in the sidebar to get started")
        st.markdown("""
        ### How it works:
        
        1. **Connect to Supabase**: Enter your Supabase URL and API key
        2. **Select Document**: Choose a Word document from your Supabase storage
        3. **Analyze**: GPT will read and analyze the document
        4. **Build Agent**: An AI agent will be created based on the document content
        5. **Test**: Try out your agent with sample questions
        6. **Save**: Store the agent configuration back to Supabase
        
        ### What you need:
        - Supabase project with storage bucket containing Word documents
        - Supabase database table to store agent configurations
        - Word documents (.docx) with content to build agents from
        """)
        return
    
    tab1, tab2, tab3 = st.tabs(["📄 Document Selection", "🔍 Analysis & Agent", "💬 Test Agent"])
    
    with tab1:
        st.header("Select Word Document")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            if st.button("Refresh Document List", type="secondary"):
                st.rerun()
            
            word_files = list_word_documents(supabase, bucket_name)
            
            if not word_files:
                st.warning(f"No Word documents found in bucket '{bucket_name}'")
                st.info("This may be due to Supabase storage permissions. You can still access files by typing the exact filename below.")
                
                st.markdown("**Manual Filename Entry:**")
                manual_filename = st.text_input(
                    "Enter the exact filename (e.g., WP Branding.docx)",
                    placeholder="WP Branding.docx",
                    help="Type the exact name of your Word document including the .docx extension"
                )
                
                if manual_filename and st.button("Analyze Document", type="primary", key="manual_analyze"):
                    with st.spinner("Downloading and analyzing document..."):
                        file_data = download_word_document(supabase, bucket_name, manual_filename)
                        
                        if file_data:
                            content = extract_text_from_docx(file_data)
                            
                            if content:
                                st.success("Document extracted successfully!")
                                
                                with st.expander("View Document Content"):
                                    st.text_area("Full Text", content['full_text'], height=300)
                                
                                analysis = analyze_document_for_agent(content['full_text'], manual_filename)
                                
                                if analysis:
                                    st.session_state.agent_data = {
                                        'document_name': manual_filename,
                                        'document_text': content['full_text'],
                                        'analysis': analysis,
                                        'system_prompt': None,
                                        'created_at': datetime.now().isoformat()
                                    }
                                    st.success("Analysis complete! Go to 'Analysis & Agent' tab")
                                    st.rerun()
            else:
                st.success(f"Found {len(word_files)} Word document(s)")
                
                selected_file = st.selectbox(
                    "Choose a document",
                    options=[f['name'] for f in word_files],
                    help="Select a Word document to analyze"
                )
                
                if selected_file and st.button("Analyze Document", type="primary"):
                    with st.spinner("Downloading and analyzing document..."):
                        file_data = download_word_document(supabase, bucket_name, selected_file)
                        
                        if file_data:
                            content = extract_text_from_docx(file_data)
                            
                            if content:
                                st.success("Document extracted successfully!")
                                
                                with st.expander("View Document Content"):
                                    st.text_area("Full Text", content['full_text'], height=300)
                                
                                analysis = analyze_document_for_agent(content['full_text'], selected_file)
                                
                                if analysis:
                                    st.session_state.agent_data = {
                                        'document_name': selected_file,
                                        'document_text': content['full_text'],
                                        'analysis': analysis,
                                        'system_prompt': None,
                                        'created_at': datetime.now().isoformat()
                                    }
                                    st.success("Analysis complete! Go to 'Analysis & Agent' tab")
                                    st.rerun()
        
        with col2:
            if word_files:
                st.metric("Documents Available", len(word_files))
    
    with tab2:
        st.header("Agent Analysis & Creation")
        
        if not st.session_state.agent_data:
            st.info("Please analyze a document first from the 'Document Selection' tab")
        else:
            agent_data = st.session_state.agent_data
            
            st.subheader(f"Document: {agent_data['document_name']}")
            
            st.markdown("### 📋 Document Analysis")
            st.markdown(agent_data['analysis'])
            
            st.divider()
            
            if agent_data.get('system_prompt'):
                st.markdown("### 🤖 Agent System Prompt")
                st.text_area("System Prompt", agent_data['system_prompt'], height=400)
                
                if agent_data.get('input_schema'):
                    st.markdown("### 📝 Designed Input Fields")
                    st.markdown("The agent has designed the following input fields for users:")
                    
                    input_schema = agent_data['input_schema']
                    for field in input_schema:
                        field_name = field.get('label', field.get('field_name', ''))
                        field_type = field.get('type', 'text')
                        required = '(Required)' if field.get('required', False) else '(Optional)'
                        description = field.get('description', '')
                        
                        st.markdown(f"- **{field_name}** {required} - {field_type}")
                        if description:
                            st.markdown(f"  - {description}")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    if st.button("Save Agent to Supabase", type="primary"):
                        save_data = {
                            'name': agent_data['document_name'].replace('.docx', '').replace('.doc', ''),
                            'document_name': agent_data['document_name'],
                            'analysis': agent_data['analysis'],
                            'system_prompt': agent_data['system_prompt'],
                            'input_schema': json.dumps(agent_data.get('input_schema', [])),
                            'created_at': agent_data['created_at'],
                            'document_content': agent_data['document_text'][:5000]
                        }
                        
                        result = save_agent_to_supabase(supabase, table_name, save_data)
                        
                        if result:
                            st.success("Agent saved to Supabase successfully!")
                
                with col2:
                    if st.button("Create New Agent"):
                        st.session_state.agent_data = None
                        st.session_state.user_context = {}
                        st.session_state.test_history = []
                        st.rerun()
            else:
                if st.button("Generate Agent System Prompt", type="primary"):
                    with st.spinner("Creating agent system prompt..."):
                        system_prompt = create_agent_from_analysis(
                            agent_data['analysis'],
                            agent_data['document_text']
                        )
                    
                    if system_prompt:
                        st.session_state.agent_data['system_prompt'] = system_prompt
                        st.success("System prompt created!")
                        
                        with st.spinner("Designing user input fields..."):
                            input_schema = design_user_inputs(
                                system_prompt,
                                agent_data['analysis']
                            )
                        
                        st.session_state.agent_data['input_schema'] = input_schema
                        
                        if input_schema:
                            st.success(f"Created {len(input_schema)} input fields!")
                        else:
                            st.warning("No input fields were designed. The agent may not require user information.")
                        
                        st.rerun()
    
    with tab3:
        st.header("Test Your Agent")
        
        if not st.session_state.agent_data or not st.session_state.agent_data.get('system_prompt'):
            st.info("Please create an agent first from the 'Analysis & Agent' tab")
        else:
            agent_data = st.session_state.agent_data
            
            st.markdown(f"**Testing agent based on:** {agent_data['document_name']}")
            
            input_schema = agent_data.get('input_schema', [])
            
            if input_schema:
                st.markdown("---")
                user_inputs = render_dynamic_form(input_schema)
                
                if 'user_context' not in st.session_state:
                    st.session_state.user_context = {}
                
                if st.button("💾 Save My Information", type="secondary"):
                    st.session_state.user_context = user_inputs
                    st.success("Information saved! The agent will use this context in conversations.")
                
                st.markdown("---")
            
            st.markdown("### Ask the Agent")
            
            if 'test_history' not in st.session_state:
                st.session_state.test_history = []
            
            for message in st.session_state.test_history:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
            
            if prompt := st.chat_input("Ask a question to test the agent"):
                st.session_state.test_history.append({"role": "user", "content": prompt})
                with st.chat_message("user"):
                    st.markdown(prompt)
                
                user_context = st.session_state.get('user_context', {})
                context_str = ""
                if user_context:
                    context_str = "\n\nUser Context:\n" + "\n".join([f"- {k}: {v}" for k, v in user_context.items()])
                
                enhanced_prompt = prompt + context_str
                
                response = test_agent(agent_data['system_prompt'], enhanced_prompt)
                
                if response:
                    st.session_state.test_history.append({"role": "assistant", "content": response})
                    with st.chat_message("assistant"):
                        st.markdown(response)

if __name__ == "__main__":
    main()
