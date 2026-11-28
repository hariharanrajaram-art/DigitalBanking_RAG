import os
import streamlit as st
from dotenv import load_dotenv

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from digital_banking_docs import PAGES, FULL_DOCUMENT_TEXT

# Load local environment if present
load_dotenv(override=True)

# Page configuration
st.set_page_config(
    page_title="ApexDigital - Banking RAG Chatbot",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #4B5563;
        margin-bottom: 1.2rem;
    }
    .badge-pill {
        display: inline-block;
        padding: 0.2rem 0.6rem;
        font-size: 0.78rem;
        font-weight: 600;
        border-radius: 9999px;
        background-color: #DBEAFE;
        color: #1E40AF;
        margin-right: 0.4rem;
    }
    .grounding-box {
        border-left: 4px solid #10B981;
        background-color: #F0FDF4;
        padding: 0.8rem;
        border-radius: 4px;
        font-size: 0.9rem;
        margin-top: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)


# API Key Resolution helper: checks st.secrets first (safe fallback), then os.getenv (.env), then sidebar overrides
def get_api_keys():
    # OpenAI Key
    openai_key = ""
    try:
        if "OPENAI_API_KEY" in st.secrets:
            openai_key = st.secrets["OPENAI_API_KEY"]
    except Exception:
        pass

    if not openai_key:
        openai_key = os.getenv("OPENAI_API_KEY", "")
    if "sidebar_openai_key" in st.session_state and st.session_state.sidebar_openai_key:
        openai_key = st.session_state.sidebar_openai_key

    # DeepSeek Key
    deepseek_key = ""
    try:
        if "DEEPSEEK_API_KEY" in st.secrets:
            deepseek_key = st.secrets["DEEPSEEK_API_KEY"]
    except Exception:
        pass

    if not deepseek_key:
        deepseek_key = os.getenv("DEEPSEEK_API_KEY", "")
    if "sidebar_deepseek_key" in st.session_state and st.session_state.sidebar_deepseek_key:
        deepseek_key = st.session_state.sidebar_deepseek_key

    return openai_key.strip(), deepseek_key.strip()


# Discover and load PDF document
def get_pdf_path():
    candidates = [
        "Apex_Digital_Banking_Platform_Guide.pdf",
        "Apex_Digital_Banking_Platform_Guide_2026.pdf",
        "DigitalBanking_RAG/Apex_Digital_Banking_Platform_Guide.pdf",
        "DigitalBanking_RAG/Apex_Digital_Banking_Platform_Guide_2026.pdf",
        "../Apex_Digital_Banking_Platform_Guide.pdf",
        "../Apex_Digital_Banking_Platform_Guide_2026.pdf",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    return None


@st.cache_data(show_spinner="Reading documents from PDF...")
def load_all_pages():
    pdf_file = get_pdf_path()
    if pdf_file:
        try:
            from langchain_community.document_loaders import PyPDFLoader
            loader = PyPDFLoader(pdf_file)
            pages = loader.load()
            for i, p in enumerate(pages):
                p.metadata["page"] = i + 1
                p.metadata["title"] = f"Apex Guide (Page {i+1})"
                p.metadata["source"] = os.path.basename(pdf_file)
            return pages, os.path.basename(pdf_file)
        except Exception as e:
            st.warning(f"Error reading PDF with PyPDFLoader ({e}). Using built-in fallback.")
    
    # Fallback if no PDF found
    docs = []
    for p in PAGES:
        docs.append(Document(
            page_content=p["content"],
            metadata={"page": p["page_number"], "title": p["title"], "source": "Built-in Knowledge Base"}
        ))
    return docs, "Built-in Knowledge Base"


# Sidebar: System Configuration & Key Management
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/bank-building.png", width=64)
    st.title("ApexDigital Ops")
    st.caption("FinTech / Digital Banking Knowledge Assistant")
    
    st.divider()
    st.markdown("### ⚙️ Engine Specifications")
    st.markdown("""
    - **Domain**: FinTech (Digital Banking)
    - **Document Source**: `Apex_Digital_Banking_Platform_Guide.pdf`
    - **Vector DB**: `FAISS` (IndexFlatL2)
    - **LLM**: `deepseek-chat` (DeepSeek-V3)
    """)

    st.divider()
    st.markdown("### 🧠 Embedding Engine")
    
    if "selected_emb_engine" not in st.session_state:
        st.session_state["selected_emb_engine"] = "OpenAI (text-embedding-3-small)"
        
    emb_engine = st.radio(
        "Select Embeddings Provider:",
        ["OpenAI (text-embedding-3-small)", "HuggingFace (Free & Local)"],
        index=0 if st.session_state["selected_emb_engine"].startswith("OpenAI") else 1,
        key="emb_engine_radio",
        help="Use HuggingFace if your OpenAI API key has zero credits or quota."
    )
    st.session_state["selected_emb_engine"] = emb_engine

    st.divider()
    st.markdown("### 🔑 API Key Status")
    
    current_openai_key, current_deepseek_key = get_api_keys()

    if emb_engine.startswith("OpenAI"):
        if current_openai_key:
            st.success("✅ OpenAI Key active (Embeddings)")
        else:
            st.error("❌ OpenAI Key missing")
    else:
        st.info("ℹ️ HuggingFace active (No OpenAI Key needed)")

    if current_deepseek_key:
        st.success("✅ DeepSeek Key active (LLM)")
    else:
        st.error("❌ DeepSeek Key missing")

    with st.expander("Override / Input API Keys"):
        st.caption("Needed on Streamlit Cloud if not configured in Secrets.")
        user_oa = st.text_input("OpenAI API Key", type="password", key="sidebar_openai_key", value=current_openai_key)
        user_ds = st.text_input("DeepSeek API Key", type="password", key="sidebar_deepseek_key", value=current_deepseek_key)
        if st.button("Apply Key Updates"):
            st.rerun()

    st.divider()
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


# Initialize cached FAISS vector store
@st.cache_resource(show_spinner="Indexing PDF chunks into FAISS vector database...")
def build_vector_store(engine_type: str, openai_api_key: str):
    loaded_pages, _ = load_all_pages()
    
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
    chunks = splitter.split_documents(loaded_pages)
    
    if engine_type.startswith("OpenAI"):
        if not openai_api_key:
            raise ValueError("OpenAI API key is missing.")
        embeddings = OpenAIEmbeddings(model="text-embedding-3-small", api_key=openai_api_key)
    else:
        from langchain_community.embeddings import HuggingFaceEmbeddings
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        
    vectorstore = FAISS.from_documents(chunks, embeddings)
    return vectorstore, chunks


openai_key, deepseek_key = get_api_keys()
selected_engine = st.session_state.get("selected_emb_engine", "OpenAI (text-embedding-3-small)")
loaded_pages, doc_source_name = load_all_pages()

# App Header
st.markdown('<div class="main-header">🏦 ApexDigital Banking RAG Assistant</div>', unsafe_allow_html=True)
engine_badge = "OpenAI text-embedding-3-small" if selected_engine.startswith("OpenAI") else "HuggingFace all-MiniLM-L6-v2 (Local)"
st.markdown(
    f'<div class="sub-header">'
    f'<span class="badge-pill">📄 Source: {doc_source_name} ({len(loaded_pages)} Pages)</span>'
    f'<span class="badge-pill">🧠 {engine_badge}</span>'
    '<span class="badge-pill">🤖 DeepSeek deepseek-chat</span>'
    '<span class="badge-pill">⚡ FAISS Vector Store</span>'
    '</div>',
    unsafe_allow_html=True
)

# Tabs
tab_chat, tab_docs, tab_metrics = st.tabs(["💬 Banking Chatbot", "📄 Ground Truth Document Inspector", "📊 Index & Chunk Analytics"])

# Load / Cache Vector store
vectorstore = None
chunks = None

try:
    if selected_engine.startswith("OpenAI"):
        if not openai_key:
            st.warning("⚠️ Please provide an OpenAI API key in `.env`, `.streamlit/secrets.toml`, or the sidebar to initialize OpenAI embeddings.")
        else:
            vectorstore, chunks = build_vector_store("OpenAI", openai_key)
    else:
        vectorstore, chunks = build_vector_store("HuggingFace", "")
except Exception as e:
    err_str = str(e)
    if "insufficient_quota" in err_str or "credit_balance_exhausted" in err_str or "429" in err_str:
        st.error("⚠️ **OpenAI Credit Exhausted (Error 429)**: Your OpenAI account currently has 0 credit balance.")
        st.markdown("""
        To resolve this:
        1. **Option 1 (Immediate / Free)**: Switch to the **free local HuggingFace embedding model** (`all-MiniLM-L6-v2`). It runs locally on CPU with zero API costs, and uses your working DeepSeek API key for responses!
        2. **Option 2 (OpenAI)**: Top up your OpenAI prepaid balance at [OpenAI Billing](https://platform.openai.com/settings/organization/billing) or paste another active key in the sidebar.
        """)
        if st.button("🚀 Switch to Free Local Embeddings (HuggingFace) Now", type="primary"):
            st.session_state["selected_emb_engine"] = "HuggingFace (Free & Local)"
            st.rerun()
    else:
        st.error(f"Failed to create FAISS vectorstore: {e}")

# ==================== TAB 1: CHATBOT ====================
with tab_chat:
    st.markdown("#### Ask questions grounded in the official Apex Digital Banking Platform Guide")
    
    # Suggested quick-test questions based on the PDF content
    st.caption("💡 Click any question to test grounded retrieval & anti-hallucination against the PDF:")
    col1, col2, col3 = st.columns(3)
    
    suggested_q = None
    with col1:
        if st.button("⚖️ What is customer liability under Reg E if notified within 2 days?"):
            suggested_q = "What is the customer liability under Reg E if notified within 2 business days?"
        if st.button("💳 What are the ATM daily withdrawal limits and card replacement rules?"):
            suggested_q = "What are the ATM daily withdrawal limits and card replacement rules?"
    with col2:
        if st.button("🛡️ What are the session timeout and Zero-Trust MFA rules?"):
            suggested_q = "What are the session timeout rules and Zero-Trust authentication requirements?"
        if st.button("📈 How is interest calculated and posted on the HYSA?"):
            suggested_q = "How is interest calculated and posted on the High-Yield Savings Account (HYSA)?"
    with col3:
        if st.button("📡 What Open Banking APIs and rate limits does Apex expose?"):
            suggested_q = "What Open Banking REST APIs and rate limits does Apex expose?"
        if st.button("🚫 Does Apex offer cryptocurrency trading accounts? (Negative test)"):
            suggested_q = "Does ApexDigital offer cryptocurrency trading accounts or crypto debit cards?"

    # Chat history state
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": f"Hello! I am your ApexDigital Operations & Compliance Assistant. I have indexed the official **{doc_source_name}** ({len(loaded_pages)} pages). You can ask me about account tiers, ATM card limits, Zero-Trust authentication, Reg E dispute timelines, HYSA interest calculations, or Open Banking APIs. All answers are strictly grounded in this document.",
                "sources": []
            }
        ]

    # Display chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("sources"):
                with st.expander("🔍 Verified Grounding Evidence (Retrieved Chunks)"):
                    for s in msg["sources"]:
                        st.markdown(f"**Source**: Page {s['page']} - *{s['title']}* (L2 Distance: `{s['score']:.4f}`)")
                        st.info(s['text'])

    # Handle user query
    user_query = st.chat_input("Ask a question about digital banking operations, compliance, or payment rails...")
    
    if suggested_q:
        user_query = suggested_q

    if user_query:
        if not deepseek_key:
            st.error("Please supply DEEPSEEK_API_KEY to generate answers.")
        elif selected_engine.startswith("OpenAI") and not openai_key:
            st.error("Please supply OPENAI_API_KEY (or switch to HuggingFace in the sidebar) to search.")
        elif not vectorstore:
            st.error("Vectorstore not initialized. Please check embedding engine status.")
        else:
            # Append user message
            st.session_state.messages.append({"role": "user", "content": user_query})
            with st.chat_message("user"):
                st.markdown(user_query)

            # Retrieve top matching chunks
            with st.chat_message("assistant"):
                with st.spinner("Searching PDF chunks in FAISS and generating grounded answer with DeepSeek..."):
                    results = vectorstore.similarity_search_with_score(user_query, k=3)
                    
                    sources = []
                    context_blocks = []
                    for doc, score in results:
                        page_num = doc.metadata.get("page", "Unknown")
                        page_title = doc.metadata.get("title", f"Page {page_num}")
                        sources.append({
                            "page": page_num,
                            "title": page_title,
                            "score": float(score),
                            "text": doc.page_content
                        })
                        context_blocks.append(f"[SOURCE: {doc_source_name} - Page {page_num}]\n{doc.page_content}")

                    context_str = "\n\n---\n\n".join(context_blocks)

                    # Prompt engineering for strict grounding
                    system_prompt = (
                        "You are an authoritative FinTech & Digital Banking Compliance AI for Apex International Digital Bank.\n"
                        "Your primary directive is to answer the user's question STRICTLY and SOLELY using the facts provided in the Context below.\n"
                        "Rules:\n"
                        "1. Rely only on clear facts mentioned in the context. Do not make assumptions or extrapolate.\n"
                        "2. If the context does not contain the answer, reply EXACTLY: "
                        "'This information is not covered in the official Apex Digital Banking Platform Guide.'\n"
                        "3. Reference the specific document page (e.g. Page 1, Page 2, Page 4) whenever stating specific limits, rules, or SLA timings.\n"
                        "4. Maintain a clear, professional, executive banking tone."
                    )

                    prompt = ChatPromptTemplate.from_messages([
                        ("system", system_prompt + "\n\nContext:\n{context}"),
                        ("human", "{question}")
                    ])

                    # Setup DeepSeek model
                    try:
                        from langchain_deepseek import ChatDeepSeek
                        llm = ChatDeepSeek(model="deepseek-chat", temperature=0.0, api_key=deepseek_key)
                    except Exception:
                        from langchain_openai import ChatOpenAI
                        llm = ChatOpenAI(
                            model="deepseek-chat",
                            api_key=deepseek_key,
                            base_url="https://api.deepseek.com",
                            temperature=0.0
                        )

                    chain = prompt | llm | StrOutputParser()
                    
                    try:
                        response_text = chain.invoke({"context": context_str, "question": user_query})
                        st.markdown(response_text)
                        
                        with st.expander("🔍 Verified Grounding Evidence (Retrieved Chunks)"):
                            for s in sources:
                                st.markdown(f"**Source**: Page {s['page']} - *{s['title']}* (L2 Distance: `{s['score']:.4f}`)")
                                st.info(s['text'])

                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": response_text,
                            "sources": sources
                        })
                    except Exception as e:
                        st.error(f"Error querying DeepSeek LLM: {e}")

# ==================== TAB 2: DOCUMENT INSPECTOR ====================
with tab_docs:
    st.markdown(f"### 📄 Ground Truth Inspector: `{doc_source_name}`")
    st.info(f"Loaded directly from `{doc_source_name}` ({len(loaded_pages)} pages). Use this tab to inspect the raw text of each page and verify that all chatbot answers are 100% grounded.")
    
    page_options = ["All Pages"] + [f"Page {i+1}" for i in range(len(loaded_pages))]
    selected_page_view = st.radio("Select Page to View:", page_options, horizontal=True)
    
    if selected_page_view == "All Pages":
        for i, p in enumerate(loaded_pages):
            with st.expander(f"📑 Page {i+1}", expanded=(i == 0)):
                st.code(p.page_content, language="markdown")
    else:
        page_idx = int(selected_page_view.split()[1]) - 1
        st.subheader(f"Page {page_idx + 1}")
        st.code(loaded_pages[page_idx].page_content, language="markdown")

# ==================== TAB 3: INDEX & CHUNK ANALYTICS ====================
with tab_metrics:
    st.markdown("### 📊 FAISS Vector Store & Chunk Explorer")
    st.write(f"Inspect how the `{doc_source_name}` document was split and indexed into the FAISS vector database.")
    
    mcol1, mcol2, mcol3, mcol4 = st.columns(4)
    mcol1.metric("Total Document Pages", len(loaded_pages))
    mcol2.metric("Total FAISS Chunks", len(chunks) if chunks else 0)
    mcol3.metric("Embedding Dimension", "1536 (OpenAI)" if selected_engine.startswith("OpenAI") else "384 (MiniLM)")
    mcol4.metric("LLM Provider", "DeepSeek-V3")
    
    st.divider()
    search_keyword = st.text_input("Filter indexed chunks by keyword:", placeholder="e.g. liability, HYSA, ATM, timeout, Reg E, 500")
    
    if chunks:
        filtered = [c for c in chunks if search_keyword.lower() in c.page_content.lower()] if search_keyword else chunks
        st.caption(f"Showing {len(filtered)} of {len(chunks)} chunks:")
        for idx, chunk in enumerate(filtered):
            page_n = chunk.metadata.get('page', '?')
            with st.expander(f"Chunk #{idx + 1} | Page {page_n} | Characters: {len(chunk.page_content)}"):
                st.write(chunk.page_content)
