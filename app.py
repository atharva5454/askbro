"""
Infocepts Data & AI - Document-Grounded Chat Application
Streamlit frontend connected to Langflow backend
"""
import streamlit as st
import requests
import os
from pathlib import Path
from typing import List, Dict, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Default configuration (can be overridden in settings)
DEFAULT_LANGFLOW_API_URL = os.getenv("LANGFLOW_API_URL", "http://localhost:7860/api/v1")

# Page configuration
st.set_page_config(
    page_title="Infocepts Data & AI - Policy Assistant",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS with Infocepts branding
def setup_css():
    """Setup custom CSS with Infocepts branding and watermark."""
    logo_path = Path("assets/logo.png")
    watermark_opacity = 0.03
    
    css = f"""
    <style>
    .stApp {{
        background-color: #f8f9fa;
    }}
    
    .main .block-container {{
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 900px;
    }}
    
    /* Watermark background */
    .stApp::before {{
        content: '';
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background-image: url('{logo_path if logo_path.exists() else ""}');
        background-repeat: no-repeat;
        background-position: center;
        background-size: 40%;
        opacity: {watermark_opacity};
        z-index: -1;
        pointer-events: none;
    }}
    
    /* Chat message styling */
    .chat-message {{
        padding: 1.25rem;
        border-radius: 0.75rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }}
    
    .chat-message.user {{
        background-color: #e3f2fd;
        margin-left: 20%;
    }}
    
    .chat-message.assistant {{
        background-color: #ffffff;
        border-left: 4px solid #1976d2;
        margin-right: 20%;
    }}
    
    /* Reference section styling */
    .reference-section {{
        margin-top: 2rem;
        padding-top: 1.5rem;
        border-top: 2px solid #e0e0e0;
        font-size: 0.9rem;
    }}
    
    .reference-item {{
        margin-bottom: 1rem;
        padding: 1rem;
        background-color: #f5f5f5;
        border-radius: 0.5rem;
        border-left: 3px solid #1976d2;
    }}
    
    /* Suggested questions styling */
    .suggested-question-btn {{
        display: inline-block;
        padding: 0.6rem 1.2rem;
        margin: 0.3rem;
        background-color: #1976d2;
        color: white !important;
        border-radius: 1.5rem;
        text-decoration: none;
        transition: all 0.3s;
        border: none;
        cursor: pointer;
        font-size: 0.9rem;
    }}
    
    .suggested-question-btn:hover {{
        background-color: #1565c0;
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }}
    
    /* Hide Streamlit default elements */
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    header {{visibility: hidden;}}
    
    /* Input area styling */
    .stTextInput > div > div > input {{
        border-radius: 1.5rem;
        padding: 0.75rem 1.25rem;
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "suggested_questions" not in st.session_state:
        st.session_state.suggested_questions = [
            "What are the key policy guidelines?",
            "How do I submit a request?",
            "What are the compliance requirements?",
            "What is the approval process?",
            "What are the consequences of non-compliance?"
        ]
    if "langflow_api_url" not in st.session_state:
        st.session_state.langflow_api_url = DEFAULT_LANGFLOW_API_URL
    if "langflow_api_key" not in st.session_state:
        st.session_state.langflow_api_key = os.getenv("LANGFLOW_API_KEY", "")
    if "uploaded_documents" not in st.session_state:
        st.session_state.uploaded_documents = []
    if "connection_status" not in st.session_state:
        st.session_state.connection_status = "Not connected"


def get_langflow_endpoint() -> str:
    """Get the Langflow API endpoint from session state."""
    api_url = st.session_state.langflow_api_url.rstrip('/')
    return api_url


def test_langflow_connection() -> bool:
    """Test the connection to Langflow API."""
    try:
        endpoint = get_langflow_endpoint()
        headers = {"Content-Type": "application/json"}
        
        # Add API key if provided
        if st.session_state.langflow_api_key:
            headers["Authorization"] = f"Bearer {st.session_state.langflow_api_key}"
        
        # Try a simple test request
        test_payload = {
            "input_value": "test",
            "output_type": "chat",
            "input_type": "chat",
            "tweaks": {}
        }
        
        response = requests.post(
            endpoint,
            json=test_payload,
            headers=headers,
            timeout=10
        )
        
        return response.status_code in [200, 400, 422]  # 400/422 might indicate API is reachable but payload is wrong
    except Exception as e:
        return False


def call_langflow_api(query: str, conversation_history: List[Dict]) -> Dict:
    """
    Call Langflow API with the user query.
    
    Args:
        query: User's question
        conversation_history: Previous conversation messages
        
    Returns:
        Response dictionary from Langflow
    """
    try:
        endpoint = get_langflow_endpoint()
        headers = {"Content-Type": "application/json"}
        
        # Add API key if provided
        if st.session_state.langflow_api_key:
            headers["Authorization"] = f"Bearer {st.session_state.langflow_api_key}"
        
        # Prepare the payload for Langflow
        # Adjust this based on your Langflow flow's input schema
        payload = {
            "input_value": query,
            "output_type": "chat",
            "input_type": "chat",
            "tweaks": {}
        }
        
        # Add conversation history if your Langflow flow supports it
        if conversation_history:
            payload["conversation_history"] = conversation_history[-5:]  # Last 5 messages
        
        response = requests.post(
            endpoint,
            json=payload,
            headers=headers,
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            # Adjust based on your Langflow flow's output structure
            return {
                "success": True,
                "response": result.get("outputs", [{}])[0].get("outputs", [{}])[0].get("results", {}).get("message", {}).get("content", ""),
                "references": result.get("references", []),
                "metadata": result.get("metadata", {})
            }
        else:
            return {
                "success": False,
                "error": f"API Error: {response.status_code} - {response.text}",
                "response": "",
                "references": []
            }
    except requests.exceptions.RequestException as e:
        return {
            "success": False,
            "error": f"Connection error: {str(e)}",
            "response": "",
            "references": []
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}",
            "response": "",
            "references": []
        }


def format_reference(ref: Dict) -> str:
    """
    Format a reference according to the specified format.
    
    Args:
        ref: Reference dictionary from Langflow
        
    Returns:
        Formatted reference string
    """
    pdf_name = ref.get("source", ref.get("pdf_name", "Unknown"))
    page = ref.get("page", ref.get("page_number", 0))
    section = ref.get("section", ref.get("section_title", "Relevant Section"))
    purpose = ref.get("purpose", ref.get("description", "Contains relevant policy information."))
    pdf_path = ref.get("filepath", ref.get("pdf_path", "#"))
    
    return f"""
---
**PDF Name:** {pdf_name}  
**Page {page}** – {section}  
**Purpose:** {purpose}  
**View PDF:** [Open PDF]({pdf_path})
---
"""


def generate_suggested_questions(conversation_context: str = "") -> List[str]:
    """
    Generate context-aware suggested questions.
    In a real implementation, this could use the conversation context
    to generate more relevant questions.
    
    Args:
        conversation_context: Current conversation context
        
    Returns:
        List of suggested questions
    """
    # Default questions - in production, these could be generated dynamically
    # based on document content and conversation context
    default_questions = [
        "What are the key policy guidelines?",
        "How do I submit a request?",
        "What are the compliance requirements?",
        "What is the approval process?",
        "What are the consequences of non-compliance?"
    ]
    
    # If there's context, you could use LLM to generate contextual questions
    # For now, return default questions
    return default_questions[:5]


def display_suggested_questions(questions: List[str]):
    """Display suggested questions above the input box."""
    if questions:
        st.markdown("### 💡 Suggested Questions")
        cols = st.columns(min(len(questions), 3))
        
        for idx, question in enumerate(questions[:5]):
            col_idx = idx % 3
            with cols[col_idx]:
                if st.button(question, key=f"suggest_{idx}", use_container_width=True):
                    st.session_state.user_input = question
                    st.rerun()


def save_uploaded_file(uploaded_file) -> str:
    """Save uploaded file to documents directory."""
    documents_dir = Path("documents")
    documents_dir.mkdir(exist_ok=True)
    
    file_path = documents_dir / uploaded_file.name
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    return str(file_path)


def upload_documents_to_langflow(file_paths: List[str]) -> bool:
    """Upload documents to Langflow (if your flow supports document upload)."""
    # This is a placeholder - adjust based on your Langflow flow's document upload endpoint
    try:
        api_url = st.session_state.langflow_api_url.rstrip('/')
        headers = {"Content-Type": "application/json"}
        
        if st.session_state.langflow_api_key:
            headers["Authorization"] = f"Bearer {st.session_state.langflow_api_key}"
        
        # Example: If Langflow has a document upload endpoint
        # upload_endpoint = f"{api_url}/upload"
        # for file_path in file_paths:
        #     with open(file_path, "rb") as f:
        #         files = {"file": f}
        #         response = requests.post(upload_endpoint, files=files, headers=headers)
        #         if response.status_code != 200:
        #             return False
        return True
    except Exception as e:
        st.error(f"Error uploading documents: {str(e)}")
        return False


def main():
    """Main Streamlit application."""
    setup_css()
    initialize_session_state()
    
    # Sidebar for Settings and Document Upload
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Langflow Connection Settings
        st.subheader("🔌 Langflow Connection")
        
        langflow_api_url = st.text_input(
            "Langflow API URL",
            value=st.session_state.langflow_api_url,
            help="Enter your Langflow API URL (e.g., http://localhost:7860/api/v1)",
            key="langflow_url_input"
        )
        
        langflow_api_key = st.text_input(
            "API Key",
            value=st.session_state.langflow_api_key,
            type="password",
            help="Enter your Langflow API key",
            key="langflow_key_input"
        )
        
        # Save settings button
        if st.button("💾 Save Settings", use_container_width=True):
            st.session_state.langflow_api_url = langflow_api_url
            st.session_state.langflow_api_key = langflow_api_key
            st.success("Settings saved!")
            st.rerun()
        
        # Test connection button
        if st.button("🔍 Test Connection", use_container_width=True):
            with st.spinner("Testing connection..."):
                if test_langflow_connection():
                    st.session_state.connection_status = "✅ Connected"
                    st.success("Connection successful!")
                else:
                    st.session_state.connection_status = "❌ Connection failed"
                    st.error("Connection failed. Please check your settings.")
        
        # Display connection status
        st.info(f"Status: {st.session_state.connection_status}")
        
        st.divider()
        
        # Document Upload Section
        st.subheader("📄 Document Upload")
        
        uploaded_files = st.file_uploader(
            "Upload PDF Documents",
            type=["pdf"],
            accept_multiple_files=True,
            help="Upload your policy PDF documents here"
        )
        
        if uploaded_files:
            if st.button("📤 Upload Documents", use_container_width=True):
                uploaded_paths = []
                with st.spinner("Uploading documents..."):
                    for uploaded_file in uploaded_files:
                        try:
                            file_path = save_uploaded_file(uploaded_file)
                            uploaded_paths.append(file_path)
                            st.session_state.uploaded_documents.append({
                                "name": uploaded_file.name,
                                "path": file_path,
                                "size": uploaded_file.size
                            })
                        except Exception as e:
                            st.error(f"Error saving {uploaded_file.name}: {str(e)}")
                
                if uploaded_paths:
                    # Optionally upload to Langflow if your flow supports it
                    # upload_documents_to_langflow(uploaded_paths)
                    st.success(f"Successfully uploaded {len(uploaded_paths)} document(s)!")
                    st.info("Note: Documents are saved locally. Ensure your Langflow flow can access them.")
        
        # Display uploaded documents
        if st.session_state.uploaded_documents:
            st.markdown("**Uploaded Documents:**")
            for doc in st.session_state.uploaded_documents:
                st.text(f"📄 {doc['name']}")
        
        st.divider()
        
        # Clear chat history
        if st.button("🗑️ Clear Chat History", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
        
        st.divider()
        st.markdown("### About")
        st.markdown("""
        This application connects to Langflow to provide
        intelligent, document-grounded responses from
        your policy PDFs.
        
        **Infocepts Data & AI**
        """)
    
    # Main content area
    # Header
    st.title("💼 Infocepts Data & AI")
    st.markdown("### Policy Document Assistant")
    st.markdown("Ask questions about your policy documents. I'll provide accurate, document-grounded answers.")
    
    # Connection status indicator
    if st.session_state.connection_status == "✅ Connected":
        st.success("✅ Connected to Langflow")
    elif st.session_state.connection_status == "❌ Connection failed":
        st.warning("⚠️ Not connected to Langflow. Please configure settings in the sidebar.")
    else:
        st.info("ℹ️ Configure Langflow connection in the sidebar to get started.")
    
    st.divider()
    
    # Display chat history
    for message in st.session_state.messages:
        role = message["role"]
        content = message["content"]
        
        with st.chat_message(role):
            st.markdown(content)
            
            # Display references if available
            if role == "assistant" and "references" in message and message["references"]:
                st.markdown('<div class="reference-section">', unsafe_allow_html=True)
                st.markdown("**References:**")
                for ref in message["references"]:
                    st.markdown(format_reference(ref), unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)
    
    # Suggested questions (display above input)
    if not st.session_state.messages or st.session_state.messages[-1]["role"] == "assistant":
        display_suggested_questions(st.session_state.suggested_questions)
    
    # Chat input
    user_input = st.chat_input("Ask a question about the policy documents...")
    
    # Handle user input
    if user_input:
        # Add user message to chat
        st.session_state.messages.append({"role": "user", "content": user_input})
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(user_input)
        
        # Get response from Langflow
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                langflow_response = call_langflow_api(
                    user_input,
                    st.session_state.messages[:-1]  # Exclude current message
                )
                
                if langflow_response["success"]:
                    response_text = langflow_response["response"]
                    references = langflow_response.get("references", [])
                    
                    # Display response
                    st.markdown(response_text)
                    
                    # Display references at the bottom
                    if references:
                        st.markdown('<div class="reference-section">', unsafe_allow_html=True)
                        st.markdown("**References:**")
                        for ref in references:
                            st.markdown(format_reference(ref), unsafe_allow_html=True)
                        st.markdown('</div>', unsafe_allow_html=True)
                    
                    # Add assistant message to chat
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response_text,
                        "references": references
                    })
                    
                    # Update suggested questions based on context
                    st.session_state.suggested_questions = generate_suggested_questions(
                        conversation_context=user_input
                    )
                else:
                    error_msg = f"I apologize, but I encountered an error: {langflow_response.get('error', 'Unknown error')}"
                    st.error(error_msg)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_msg,
                        "references": []
                    })
        
        st.rerun()


if __name__ == "__main__":
    main()

