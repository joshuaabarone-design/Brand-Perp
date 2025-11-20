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
        st.session_state.brand_guidelines = {}
        st.session_state.image_reviews = []
    
    agent = st.session_state.agent
    
    st.sidebar.markdown(f"### {agent.get('name', 'Branding Agent')}")
    st.sidebar.markdown(f"**Source:** {agent.get('document_name', 'N/A')}")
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
    
    with tab3:
        st.markdown("### Review Images Against Brand Guidelines")
        st.markdown("Upload images to check their brand fluency and consistency with your brand standards.")
        
        with st.expander("📋 Brand Guidelines", expanded=True):
            st.markdown("Define your brand standards to get more accurate feedback:")
            
            col1, col2 = st.columns(2)
            
            with col1:
                brand_colors = st.text_area(
                    "Brand Colors",
                    value=st.session_state.brand_guidelines.get('Brand Colors', ''),
                    placeholder="e.g., Primary: #0066CC (Blue), Secondary: #FF6B35 (Orange), Accent: #2ECC71",
                    height=80,
                    key="brand_colors_input"
                )
                
                typography = st.text_area(
                    "Typography",
                    value=st.session_state.brand_guidelines.get('Typography', ''),
                    placeholder="e.g., Headings: Montserrat Bold, Body: Open Sans Regular",
                    height=80,
                    key="typography_input"
                )
                
                tone_voice = st.text_area(
                    "Tone & Voice",
                    value=st.session_state.brand_guidelines.get('Tone & Voice', ''),
                    placeholder="e.g., Professional yet approachable, clear and concise, avoid jargon",
                    height=80,
                    key="tone_voice_input"
                )
            
            with col2:
                visual_style = st.text_area(
                    "Visual Style",
                    value=st.session_state.brand_guidelines.get('Visual Style', ''),
                    placeholder="e.g., Minimalist design, clean lines, plenty of white space, modern aesthetic",
                    height=80,
                    key="visual_style_input"
                )
                
                logo_usage = st.text_area(
                    "Logo Usage",
                    value=st.session_state.brand_guidelines.get('Logo Usage', ''),
                    placeholder="e.g., Minimum size 40px, clear space on all sides, don't distort or rotate",
                    height=80,
                    key="logo_usage_input"
                )
                
                other_guidelines = st.text_area(
                    "Other Guidelines",
                    value=st.session_state.brand_guidelines.get('Other Guidelines', ''),
                    placeholder="e.g., Always use rounded corners, avoid gradients, maintain 60-30-10 color rule",
                    height=80,
                    key="other_guidelines_input"
                )
            
            if st.button("💾 Save Brand Guidelines", type="primary"):
                st.session_state.brand_guidelines = {
                    'Brand Colors': brand_colors,
                    'Typography': typography,
                    'Tone & Voice': tone_voice,
                    'Visual Style': visual_style,
                    'Logo Usage': logo_usage,
                    'Other Guidelines': other_guidelines
                }
                st.success("✅ Brand guidelines saved!")
        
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
