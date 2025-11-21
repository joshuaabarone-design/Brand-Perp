import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
import json
from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception

st.set_page_config(
    page_title="Creative Data Insights",
    page_icon="📊",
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
        or (hasattr(exception, "status_code") and exception.status_code == 429)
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

def load_data(uploaded_file):
    """Load CSV or Excel file into a pandas DataFrame."""
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        elif uploaded_file.name.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(uploaded_file)
        else:
            st.error("Unsupported file format. Please upload CSV or Excel files.")
            return None
        return df
    except Exception as e:
        st.error(f"Error loading file: {str(e)}")
        return None

def get_data_summary(df):
    """Generate a comprehensive summary of the dataset."""
    summary = {
        "rows": len(df),
        "columns": len(df.columns),
        "column_names": df.columns.tolist(),
        "numeric_columns": df.select_dtypes(include=[np.number]).columns.tolist(),
        "categorical_columns": df.select_dtypes(include=['object']).columns.tolist(),
        "missing_values": df.isnull().sum().to_dict(),
        "sample_data": df.head(5).to_dict('records')
    }
    
    numeric_stats = {}
    for col in summary["numeric_columns"]:
        numeric_stats[col] = {
            "mean": float(df[col].mean()),
            "median": float(df[col].median()),
            "std": float(df[col].std()),
            "min": float(df[col].min()),
            "max": float(df[col].max())
        }
    summary["numeric_stats"] = numeric_stats
    
    return summary

def generate_ai_insights(df):
    """Generate AI-powered insights from the data."""
    try:
        with st.spinner("Analyzing your data with AI..."):
            summary = get_data_summary(df)
            
            prompt = f"""You are a data analyst helping creative professionals understand their data. 
            
Analyze this dataset and provide actionable insights:

Dataset Overview:
- Rows: {summary['rows']}
- Columns: {summary['columns']}
- Column Names: {', '.join(summary['column_names'])}
- Numeric Columns: {', '.join(summary['numeric_columns']) if summary['numeric_columns'] else 'None'}
- Categorical Columns: {', '.join(summary['categorical_columns']) if summary['categorical_columns'] else 'None'}

Numeric Statistics:
{json.dumps(summary['numeric_stats'], indent=2)}

Sample Data (first 5 rows):
{json.dumps(summary['sample_data'], indent=2)}

Please provide:
1. Key Trends: What patterns do you see in the data?
2. Notable Insights: What stands out or is surprising?
3. Recommendations: What actions should a creative professional take based on this data?
4. Potential Questions: What questions should they explore further?

Format your response in clear sections with bullet points."""

            messages = [{"role": "user", "content": prompt}]
            insights = call_openai(messages)
            return insights
    except Exception as e:
        st.error(f"Failed to generate insights: {str(e)}")
        return None

def detect_trends(df):
    """Detect trends in numeric columns."""
    trends = {}
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    
    for col in numeric_cols:
        if len(df) > 1:
            values = df[col].dropna()
            if len(values) > 0:
                correlation = np.corrcoef(range(len(values)), values)[0, 1]
                if correlation > 0.5:
                    trends[col] = "Increasing"
                elif correlation < -0.5:
                    trends[col] = "Decreasing"
                else:
                    trends[col] = "Stable"
    
    return trends

def create_visualizations(df):
    """Create interactive visualizations for the data."""
    figs = []
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
    
    if len(numeric_cols) >= 2:
        fig = px.scatter(df, x=numeric_cols[0], y=numeric_cols[1], 
                        title=f"{numeric_cols[0]} vs {numeric_cols[1]}",
                        hover_data=df.columns)
        figs.append(("Scatter Plot", fig))
    
    if len(numeric_cols) >= 1:
        for col in numeric_cols[:3]:
            fig = px.line(df.reset_index(), x='index', y=col, 
                         title=f"{col} Over Time",
                         labels={'index': 'Index', col: col})
            figs.append((f"{col} Trend", fig))
    
    if len(categorical_cols) >= 1 and len(df) > 0:
        for col in categorical_cols[:2]:
            value_counts = df[col].value_counts().head(10)
            fig = px.bar(x=value_counts.index, y=value_counts.values,
                        title=f"Distribution of {col}",
                        labels={'x': col, 'y': 'Count'})
            figs.append((f"{col} Distribution", fig))
    
    if len(numeric_cols) >= 1:
        for col in numeric_cols[:3]:
            fig = px.histogram(df, x=col, title=f"Distribution of {col}",
                             nbins=30)
            figs.append((f"{col} Histogram", fig))
    
    if len(numeric_cols) >= 3:
        correlation_matrix = df[numeric_cols].corr()
        fig = px.imshow(correlation_matrix, 
                       title="Correlation Heatmap",
                       labels=dict(color="Correlation"),
                       color_continuous_scale="RdBu_r",
                       aspect="auto")
        figs.append(("Correlation Heatmap", fig))
    
    return figs

def chat_with_data(df, user_question):
    """Allow users to ask questions about their data in natural language."""
    try:
        with st.spinner("Thinking..."):
            summary = get_data_summary(df)
            
            prompt = f"""You are a data analyst assistant helping creative professionals understand their data.

Dataset Overview:
- Rows: {summary['rows']}
- Columns: {summary['columns']}
- Column Names: {', '.join(summary['column_names'])}

Numeric Statistics:
{json.dumps(summary['numeric_stats'], indent=2)}

Sample Data (first 5 rows):
{json.dumps(summary['sample_data'], indent=2)}

User Question: {user_question}

Provide a clear, concise answer based on the data. If you can calculate specific values, include them. Be helpful and actionable."""

            messages = [{"role": "user", "content": prompt}]
            answer = call_openai(messages)
            return answer
    except Exception as e:
        error_msg = f"Sorry, I encountered an error: {str(e)}"
        st.error(error_msg)
        return error_msg

def main():
    st.title("📊 Creative Data Insights")
    st.markdown("Discover insights and trends in your data using AI")
    
    if 'df' not in st.session_state:
        st.session_state.df = None
    if 'insights' not in st.session_state:
        st.session_state.insights = None
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    st.sidebar.header("Upload Your Data")
    uploaded_file = st.sidebar.file_uploader(
        "Choose a CSV or Excel file",
        type=['csv', 'xlsx', 'xls'],
        help="Upload your data file to get started"
    )
    
    if uploaded_file is not None:
        if st.session_state.df is None or st.sidebar.button("Reload Data"):
            df = load_data(uploaded_file)
            if df is not None:
                st.session_state.df = df
                st.session_state.insights = None
                st.session_state.chat_history = []
                st.success(f"Loaded {len(df)} rows and {len(df.columns)} columns")
    
    if st.session_state.df is not None:
        df = st.session_state.df
        
        tab1, tab2, tab3, tab4 = st.tabs(["📈 Dashboard", "🔍 AI Insights", "📊 Visualizations", "💬 Chat with Data"])
        
        with tab1:
            st.header("Data Overview")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Rows", len(df))
            with col2:
                st.metric("Total Columns", len(df.columns))
            with col3:
                numeric_cols = len(df.select_dtypes(include=[np.number]).columns)
                st.metric("Numeric Columns", numeric_cols)
            with col4:
                missing = df.isnull().sum().sum()
                st.metric("Missing Values", missing)
            
            st.subheader("Trend Detection")
            trends = detect_trends(df)
            if trends:
                trend_cols = st.columns(len(trends))
                for idx, (col, trend) in enumerate(trends.items()):
                    with trend_cols[idx]:
                        if trend == "Increasing":
                            st.metric(col, trend, "↗️")
                        elif trend == "Decreasing":
                            st.metric(col, trend, "↘️")
                        else:
                            st.metric(col, trend, "→")
            
            st.subheader("Data Preview")
            st.dataframe(df.head(10), use_container_width=True)
            
            with st.expander("View Statistics"):
                st.write(df.describe())
        
        with tab2:
            st.header("AI-Powered Insights")
            
            if st.button("Generate Insights", type="primary"):
                insights = generate_ai_insights(df)
                st.session_state.insights = insights
            
            if st.session_state.insights:
                st.markdown(st.session_state.insights)
        
        with tab3:
            st.header("Interactive Visualizations")
            
            visualizations = create_visualizations(df)
            
            if visualizations:
                for title, fig in visualizations:
                    st.subheader(title)
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No visualizations available for this dataset.")
        
        with tab4:
            st.header("Ask Questions About Your Data")
            st.markdown("Ask me anything about your data in plain English!")
            
            for message in st.session_state.chat_history:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
            
            if prompt := st.chat_input("What would you like to know about your data?"):
                st.session_state.chat_history.append({"role": "user", "content": prompt})
                with st.chat_message("user"):
                    st.markdown(prompt)
                
                answer = chat_with_data(df, prompt)
                st.session_state.chat_history.append({"role": "assistant", "content": answer})
                with st.chat_message("assistant"):
                    st.markdown(answer)
    
    else:
        st.info("👈 Upload a CSV or Excel file to get started!")
        
        st.markdown("""
        ### Features
        
        - **📈 Dashboard**: View key metrics, trends, and data preview
        - **🔍 AI Insights**: Get automated insights powered by GPT-5
        - **📊 Visualizations**: Interactive charts and graphs
        - **💬 Chat**: Ask questions about your data in natural language
        
        ### Supported File Types
        - CSV (.csv)
        - Excel (.xlsx, .xls)
        """)

if __name__ == "__main__":
    main()
