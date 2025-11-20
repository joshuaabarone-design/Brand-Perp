import streamlit as st
import os
import base64
from openai import OpenAI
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
    try:
        all_messages = [{"role": "system", "content": system_prompt}]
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
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error in chat_with_agent: {error_details}")
        return f"I encountered an error: {str(e)}. Please try again or contact support if this persists."

def generate_brand_image(client: OpenAI, prompt: str, size: str = "1024x1024") -> Optional[str]:
    """Generate a branding image using gpt-image-1 (returns base64)"""
    try:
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
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error in generate_brand_image: {error_details}")
        st.error(f"Image generation failed: {str(e)}")
        return None

def get_default_agent() -> Dict[str, Any]:
    """Get default branding agent configuration"""
    return {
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
    
    if not client:
        st.stop()
    
    if 'agent_loaded' not in st.session_state:
        agent = get_default_agent()
        st.session_state.agent = agent
        st.session_state.agent_loaded = True
        st.session_state.user_context = {}
        st.session_state.chat_history = []
    
    agent = st.session_state.agent
    
    st.sidebar.markdown(f"### {agent.get('name', 'Branding Agent')}")
    st.sidebar.markdown(f"**Source:** {agent.get('document_name', 'N/A')}")
    st.sidebar.markdown("---")
    st.sidebar.markdown("💡 **Tips:**")
    st.sidebar.markdown("- Ask about branding strategies")
    st.sidebar.markdown("- Get marketing advice")
    st.sidebar.markdown("- Generate brand visuals")
    st.sidebar.markdown("- Create logo concepts")
    st.sidebar.markdown("- Design social media posts")
    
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
    
    tab1, tab2 = st.tabs(["💬 Chat", "🎨 Generate Images"])
    
    with tab1:
        st.markdown("### Chat with Your Branding Agent")
        
        for message in st.session_state.chat_history:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
        
        if prompt := st.chat_input("Ask me anything about your brand, marketing, or business..."):
            user_context = st.session_state.get('user_context', {})
            
            messages = []
            
            if user_context:
                context_str = "User Information:\n" + "\n".join([f"- {k}: {v}" for k, v in user_context.items() if v])
                messages.append({"role": "system", "content": context_str})
            
            for msg in st.session_state.chat_history:
                messages.append({"role": msg["role"], "content": msg["content"]})
            
            messages.append({"role": "user", "content": prompt})
            
            response = chat_with_agent(
                client,
                agent.get('system_prompt', ''),
                messages
            )
            
            st.session_state.chat_history.append({"role": "user", "content": prompt})
            st.session_state.chat_history.append({"role": "assistant", "content": response})
            st.rerun()
    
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

if __name__ == "__main__":
    main()
