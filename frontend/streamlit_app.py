import streamlit as st
import requests
from typing import List, Dict
import json

# Page configuration
st.set_page_config(
    page_title="AutoResearch Copilot",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .stApp {
        max-width: 1400px;
        margin: 0 auto;
    }
    .citation-box {
        background-color: #f0f2f6;
        padding: 12px;
        border-radius: 8px;
        margin: 8px 0;
        border-left: 4px solid #1f77b4;
    }
    .confidence-high {
        color: #00CC00;
        font-weight: bold;
    }
    .confidence-med {
        color: #FFA500;
        font-weight: bold;
    }
    .confidence-low {
        color: #FF0000;
        font-weight: bold;
    }
    .agent-trace {
        background-color: #f8f9fa;
        padding: 10px;
        border-radius: 5px;
        font-size: 0.9em;
    }
</style>
""", unsafe_allow_html=True)

# API Configuration
API_BASE_URL = "http://localhost:8000/api/v1"

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "next_query" not in st.session_state:
    st.session_state.next_query = None

# Sidebar
with st.sidebar:
    st.title("🔬 AutoResearch Copilot")
    st.markdown("---")
    
    # Document Upload Section
    st.header("📄 Upload Documents")
    st.write("Upload PDF files to build your knowledge base")
    
    uploaded_files = st.file_uploader(
        "Choose PDF files",
        type=["pdf"],
        accept_multiple_files=True,
        help="Upload research papers, documents, or any PDF files"
    )
    
    if uploaded_files and st.button("📤 Index Documents", type="primary"):
        with st.spinner("Indexing documents... This may take a moment."):
            try:
                files = [("files", (f.name, f, "application/pdf")) for f in uploaded_files]
                response = requests.post(
                    f"{API_BASE_URL}/documents/upload",
                    files=files
                )
                
                if response.status_code == 200:
                    data = response.json()
                    st.success(f"✅ Indexed {data['chunks_created']} chunks from {data['filename']}")
                else:
                    st.error(f"❌ Error: {response.text}")
            except Exception as e:
                st.error(f"❌ Failed to upload: {e}")
    
    st.markdown("---")
    
    # Settings
    st.header("⚙️ Settings")
    top_k = st.slider(
        "Number of sources",
        min_value=1,
        max_value=20,
        value=5,
        help="Number of relevant documents to retrieve"
    )
    
    confidence_threshold = st.slider(
        "Confidence threshold",
        min_value=0.0,
        max_value=1.0,
        value=0.7,
        step=0.05,
        help="Minimum relevance score for documents"
    )
    
    st.markdown("---")
    
    # System Status
    st.header("📊 System Status")
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=2)
        if response.status_code == 200:
            st.success("✅ Backend is running")
        else:
            st.error("❌ Backend error")
    except:
        st.error("❌ Cannot connect to backend")
    
    try:
        response = requests.get(f"{API_BASE_URL}/documents", timeout=2)
        if response.status_code == 200:
            data = response.json()
            st.info(f"📚 {data['count']} documents indexed")
    except:
        pass
    
    st.markdown("---")
    st.caption("Powered by FastAPI, LlamaIndex, LangChain, LangGraph")

# Main content
st.title("🤖 AI Research Assistant")
st.markdown("""
Ask complex research questions and get **citation-backed answers** from your knowledge base.
The system uses **5 specialized AI agents** to plan, retrieve, reason, verify, and format responses.
""")

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
        # Display citations if available
        if "citations" in message and message["citations"]:
            with st.expander(f"📚 View {len(message['citations'])} Citations"):
                for i, citation in enumerate(message["citations"]):
                    page_text = f"Page {citation.get('page')}" if citation.get('page') else "N/A"
                    st.markdown(f"""
                    <div class="citation-box">
                        <strong>Source {i+1}:</strong> {citation['document']}<br>
                        <strong>{page_text}</strong> | 
                        <strong>Relevance:</strong> {citation['relevance_score']:.2%}<br>
                        <em>{citation['excerpt']}</em>
                    </div>
                    """, unsafe_allow_html=True)
        
        # Display confidence score
        if "confidence" in message:
            conf = message["confidence"]
            if conf > 0.8:
                conf_class = "confidence-high"
                conf_label = "High"
            elif conf > 0.6:
                conf_class = "confidence-med"
                conf_label = "Medium"
            else:
                conf_class = "confidence-low"
                conf_label = "Low"
            
            st.markdown(
                f'<p class="{conf_class}">🎯 Confidence: {conf:.1%} ({conf_label})</p>',
                unsafe_allow_html=True
            )
        
        # Display follow-up questions
        if "follow_ups" in message and message["follow_ups"]:
            st.markdown("**💡 Suggested follow-up questions:**")
            cols = st.columns(2)
            for idx, fq in enumerate(message["follow_ups"]):
                col = cols[idx % 2]
                with col:
                    if st.button(f"❓ {fq}", key=f"fq_{hash(fq)}_{idx}"):
                        st.session_state.next_query = fq
                        st.rerun()
        
        # Display agent trace
        if "agent_trace" in message and message["agent_trace"]:
            with st.expander("🔍 View Agent Reasoning Trace"):
                for trace in message["agent_trace"]:
                    st.markdown(f"""
                    <div class="agent-trace">
                        <strong>Agent:</strong> {trace.get('agent', 'Unknown')}<br>
                        <strong>Action:</strong> {trace.get('action', 'N/A')}<br>
                        <strong>Details:</strong> {json.dumps(trace.get('output', {}), indent=2)}
                    </div>
                    """, unsafe_allow_html=True)

# Handle follow-up question clicks
if st.session_state.next_query:
    prompt = st.session_state.next_query
    st.session_state.next_query = None
else:
    # Chat input
    prompt = st.chat_input("Ask a research question...")

if prompt:
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Get AI response
    with st.chat_message("assistant"):
        with st.spinner("🔄 Researching... (Running through 5 AI agents)"):
            try:
                payload = {
                    "query": prompt,
                    "top_k": top_k,
                    "confidence_threshold": confidence_threshold
                }
                
                response = requests.post(
                    f"{API_BASE_URL}/query",
                    json=payload,
                    timeout=120  # 2 minutes timeout for complex queries
                )
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # Display answer
                    st.markdown(data["answer"])
                    
                    # Store message with metadata
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": data["answer"],
                        "citations": data["citations"],
                        "confidence": data["confidence"],
                        "follow_ups": data["follow_up_questions"],
                        "agent_trace": data["reasoning_trace"]
                    })
                    
                    # Display citations
                    if data["citations"]:
                        with st.expander(f"📚 View {len(data['citations'])} Citations"):
                            for i, citation in enumerate(data["citations"]):
                                page_text = f"Page {citation.get('page')}" if citation.get('page') else "N/A"
                                st.markdown(f"""
                                <div class="citation-box">
                                    <strong>Source {i+1}:</strong> {citation['document']}<br>
                                    <strong>{page_text}</strong> | 
                                    <strong>Relevance:</strong> {citation['relevance_score']:.2%}<br>
                                    <em>{citation['excerpt']}</em>
                                </div>
                                """, unsafe_allow_html=True)
                    
                    # Display confidence
                    conf = data["confidence"]
                    if conf > 0.8:
                        conf_class = "confidence-high"
                        conf_label = "High"
                    elif conf > 0.6:
                        conf_class = "confidence-med"
                        conf_label = "Medium"
                    else:
                        conf_class = "confidence-low"
                        conf_label = "Low"
                    
                    st.markdown(
                        f'<p class="{conf_class}">🎯 Confidence: {conf:.1%} ({conf_label})</p>',
                        unsafe_allow_html=True
                    )
                    
                    # Display follow-ups
                    if data["follow_up_questions"]:
                        st.markdown("**💡 Suggested follow-up questions:**")
                        cols = st.columns(2)
                        for idx, fq in enumerate(data["follow_up_questions"]):
                            col = cols[idx % 2]
                            with col:
                                st.button(f"❓ {fq}", key=f"fq_new_{hash(fq)}_{idx}")
                    
                    # Display agent trace
                    with st.expander("🔍 View Agent Reasoning Trace"):
                        for trace in data["reasoning_trace"]:
                            st.json(trace)
                    
                    st.rerun()
                    
                else:
                    st.error(f"❌ Error: {response.text}")
                    
            except requests.exceptions.Timeout:
                st.error("⏱️ Request timed out. The query may be too complex. Try simplifying it.")
            except Exception as e:
                st.error(f"❌ Failed to get response: {e}")

# Footer
st.markdown("---")
st.caption("💡 Tip: Upload PDF documents to build your knowledge base, then ask questions!")
