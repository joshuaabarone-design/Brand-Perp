"""
AI Tools Hub - Deployment Entry Point
This file serves as the main launcher for the AI Tools Hub application.
Compatible with deployment configuration.
"""

import streamlit as st

st.set_page_config(
    page_title="AI Marketing Suite",
    page_icon="🎨",
    layout="wide"
)

st.title("🎨 AI Marketing Suite")
st.markdown("### Professional AI tools for branding and business insights")

col1, col2 = st.columns(2)

with col1:
    st.markdown("## 🎨 Branding Agent")
    st.markdown("""
    **AI-powered branding and marketing consultation**
    
    Features:
    - 💬 Chat with expert branding AI
    - 🖼️ Generate logos and visual assets
    - 📋 Create comprehensive brand guidelines
    - 🔍 Review brand consistency
    - 💾 Save and manage guidelines (login required)
    """)
    
    if st.button("🎨 Launch Branding Agent", type="primary", use_container_width=True, key="branding"):
        st.switch_page("pages/brand_agent.py")

with col2:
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

st.markdown("---")

st.markdown("""
### 💡 Quick Start Guide

**New here?** Choose a tool above to get started!

**🎨 Branding Agent** - No login required for basic features
- Create an account to save brand guidelines permanently
- See `SUPABASE_SETUP_GUIDE.md` for database setup

**📊 Data Insights** - Works entirely in your session
- Upload CSV/Excel files and get AI-powered insights
- No account needed

### 🔐 Authentication

The Branding Agent supports **optional** authentication:
- ✅ Use all features without logging in (temporary session storage)
- ✅ Create a free account to save brand guidelines permanently
- ✅ Access your saved guidelines from any device

### 📚 Documentation

- **Branding Agent Database Setup**: `SUPABASE_SETUP_GUIDE.md`
- **Project Overview**: `replit.md`
""")

st.markdown("---")
st.markdown("Built with ❤️ using Streamlit, OpenAI GPT-4o, and Supabase")
