from dotenv import load_dotenv
load_dotenv()
print("AWS KEY:", os.getenv("AWS_ACCESS_KEY_ID"))
import streamlit as st
import boto3
import os
import logging
from botocore.exceptions import ClientError


# ==========================================
# 1. CONFIGURATION & LOGGING SETUP
# ==========================================
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Environment Variables
REGION = os.getenv("AWS_REGION", "us-east-1")
KNOWLEDGE_BASE_ID = os.getenv("KNOWLEDGE_BASE_ID")
# Defaulting to Claude 3 Sonnet as it is highly recommended for RAG tasks
DEFAULT_MODEL_ARN = f"arn:aws:bedrock:{REGION}::foundation-model/anthropic.claude-3-sonnet-20240229-v1:0"
MODEL_ARN = os.getenv("MODEL_ARN", DEFAULT_MODEL_ARN)

# ==========================================
# 2. CORE FUNCTIONS
# ==========================================
@st.cache_resource
def init_bedrock_client():
    """Initializes and caches the Amazon Bedrock runtime client."""
    try:
        return boto3.client(
            'bedrock-agent-runtime',
            region_name=REGION,
            aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
            aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY")
        )
    except Exception as e:
        logger.error(f"Failed to initialize Bedrock client: {e}")
        return None

def query_knowledge_base(client, query: str, session_id: str = None):
    """
    Sends a natural language query to Amazon Bedrock Knowledge Base.
    Utilizes the retrieve_and_generate API for built-in RAG capabilities.
    """
    if not KNOWLEDGE_BASE_ID:
        raise ValueError("KNOWLEDGE_BASE_ID environment variable is missing.")

    request_payload = {
        "input": {"text": query},
        "retrieveAndGenerateConfiguration": {
            "type": "KNOWLEDGE_BASE",
            "knowledgeBaseConfiguration": {
                "knowledgeBaseId": KNOWLEDGE_BASE_ID,
                "modelArn": MODEL_ARN
            }
        }
    }
    
    # Maintain multi-turn context if session exists
    if session_id:
        request_payload["sessionId"] = session_id

    logger.info(f"Querying Bedrock KB: '{query[:50]}...'")
    response = client.retrieve_and_generate(**request_payload)
    return response

def parse_citations(citations_list):
    """Extracts text chunks and source URIs from Bedrock citations."""
    sources = []
    if not citations_list:
        return sources

    for citation in citations_list:
        retrieved_references = citation.get('retrievedReferences', [])
        for ref in retrieved_references:
            text = ref.get('content', {}).get('text', '')
            # Handle standard S3 locations or fallback to general identifier
            uri = ref.get('location', {}).get('s3Location', {}).get('uri', 'Zoom Power General Trading LLC Catalogue')
            if text:
                sources.append({"text": text, "uri": uri})
    return sources

# ==========================================
# 3. STREAMLIT UI & MAIN LOGIC
# ==========================================
def main():
    # Page Setup
    st.set_page_config(
        page_title="Enterprise Knowledge Assistant",
        page_icon="🏢",
        layout="centered",
        initial_sidebar_state="expanded"
    )

    # Sidebar UI
    with st.sidebar:
        st.title("🏢 Enterprise KB")
        st.markdown("---")
        st.markdown(
            "**Zoom Power General Trading LLC**\n\n"
            "This enterprise assistant allows you to securely query our private product catalogues, "
            "manuals, and company documentation.\n\n"
            "Responses are directly grounded in the authoritative Knowledge Base."
        )
        st.markdown("---")
        st.markdown("**How to use:**")
        st.markdown(
            "1. Enter your question below.\n"
            "2. Read the synthesized answer.\n"
            "3. Expand '📚 View Sources' to audit the exact document chunks used for the response."
        )
        if st.button("Clear Conversation", type="primary"):
            st.session_state.messages = []
            st.session_state.session_id = None
            st.rerun()

    # Main Header
    st.title("Enterprise Knowledge Assistant")
    st.caption("Powered by Amazon Bedrock & Claude 3")

    # Initialization
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "session_id" not in st.session_state:
        st.session_state.session_id = None

    client = init_bedrock_client()

    if not KNOWLEDGE_BASE_ID:
        st.warning("⚠️ **System Configuration Required:** Please set the `KNOWLEDGE_BASE_ID` environment variable.")
        st.stop()

    if not client:
        st.error("⚠️ **System Error:** Cannot connect to AWS Bedrock. Please check your credentials.")
        st.stop()

    # Render previous messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            # Render citations if they exist for assistant messages
            if "citations" in msg and msg["citations"]:
                with st.expander("📚 View Sources"):
                    for idx, source in enumerate(msg["citations"]):
                        st.markdown(f"**Source {idx + 1}:** `{source['uri']}`")
                        st.info(source["text"])

    # Chat Input
    if prompt := st.chat_input("Ask about Zoom Power products, specs, or policies..."):
        
        # 1. Display User Message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # 2. Process AI Response
        with st.chat_message("assistant"):
            with st.spinner("Searching Enterprise Knowledge Base..."):
                try:
                    # API Call
                    response = query_knowledge_base(
                        client=client,
                        query=prompt,
                        session_id=st.session_state.session_id
                    )

                    # Extract Data
                    answer = response.get('output', {}).get('text', "No information found in the knowledge base.")
                    citations = response.get('citations', [])
                    parsed_sources = parse_citations(citations)

                    # Capture sessionId to maintain conversational context
                    if 'sessionId' in response:
                        st.session_state.session_id = response['sessionId']

                    # Render Answer
                    st.markdown(answer)

                    # Render Citations
                    if parsed_sources:
                        with st.expander("📚 View Sources"):
                            for idx, source in enumerate(parsed_sources):
                                st.markdown(f"**Source {idx + 1}:** `{source['uri']}`")
                                st.info(source["text"])
                    elif answer != "No information found in the knowledge base.":
                        st.caption("No direct quotes were cited, but the response was synthesized from available context.")

                    # Save to state
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "citations": parsed_sources
                    })

                except ClientError as e:
                    logger.error(f"AWS API Error: {e}")
                    st.error(f"AWS API Error: Ensure your IAM role has permissions for `bedrock:RetrieveAndGenerate`. Details: {e.response['Error']['Message']}")
                except Exception as e:
                    logger.error(f"Unexpected Error: {e}")
                    st.error("An unexpected application error occurred while processing your request.")

if __name__ == "__main__":
    main()