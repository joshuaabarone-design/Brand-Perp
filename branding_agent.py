"""
AI Tools Hub - Deployment Entry Point
This file serves as the main launcher for the AI Tools Hub application.
Compatible with deployment configuration.
"""

import streamlit as st

st.set_page_config(
    page_title="AI Tools Hub",
    page_icon="🚀",
    layout="wide"
)

st.title("🚀 AI Tools Hub")
st.markdown("### Choose the tool you want to use:")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("## 📊 Data Insights")
    st.markdown("""
    **AI-powered data analysis and visualization**
    
    Features:
    - 📈 Interactive dashboards
    - 🔍 AI-generated insights
    - 📊 Beautiful visualizations
    - 💬 Chat with your data
    - 📁 Upload CSV/Excel files
    """)
    
    if st.button("📊 Launch Data Insights", type="primary", use_container_width=True, key="data"):
        st.switch_page("pages/data_insights.py")

with col2:
    st.markdown("## 🎨 Branding Agent")
    st.markdown("""
    **AI-powered branding and marketing**
    
    Features:
    - 💬 Chat with branding expert AI
    - 🖼️ Generate logos and visual assets
    - 📋 Create comprehensive brand guidelines
    - 🔍 Review brand consistency
    - 💾 Save and manage guidelines (login)
    """)
    
    if st.button("🎨 Launch Branding Agent", type="primary", use_container_width=True, key="branding"):
        st.switch_page("pages/branding_agent.py")

with col3:
    st.markdown("## 🤖 Agent Builder")
    st.markdown("""
    **Create custom AI agents from documents**
    
    Features:
    - 📄 Upload Word documents
    - 🧠 AI analyzes content
    - ⚙️ Auto-generate system prompts
    - 📝 Create dynamic forms
    - 💾 Save agent configs (login)
    """)
    
    if st.button("🤖 Launch Agent Builder", type="primary", use_container_width=True, key="agent"):
        st.switch_page("pages/gpt_agent_builder.py")

st.markdown("---")

st.markdown("""
### 💡 Quick Start Guide

**New here?** Choose any tool above to get started - no login required!

**Need persistent storage?**
- 🎨 Branding Agent: See `SUPABASE_SETUP_GUIDE.md`
- 🤖 Agent Builder: See `AGENT_BUILDER_SETUP_GUIDE.md`

### 🔧 What Each Tool Does

| Tool | Best For | Storage |
|------|----------|---------|
| 📊 **Data Insights** | Analyzing CSV/Excel data, creating charts | Session only |
| 🎨 **Branding Agent** | Brand strategy, visual assets, guidelines | Session + Database (optional) |
| 🤖 **Agent Builder** | Building custom AI agents from documents | Session + Database (optional) |

### 🔐 Authentication

The Branding Agent and Agent Builder support **optional** Supabase authentication:
- ✅ Use all features without logging in (temporary session storage)
- ✅ Create a free account to save your work permanently
- ✅ Access your saved data from any device

### 📚 Documentation

- **Branding Agent Setup**: `SUPABASE_SETUP_GUIDE.md`
- **Agent Builder Setup**: `AGENT_BUILDER_SETUP_GUIDE.md`
- **Project Overview**: `replit.md`
""")

st.markdown("---")
st.markdown("Built with ❤️ using Streamlit, OpenAI GPT-4o/GPT-5, and Supabase")
