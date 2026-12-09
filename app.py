
import streamlit as st
import requests
import hashlib

from document_loader import extract_pdf_text

from database import (
    create_session,
    get_messages,
    save_message,
    list_sessions,
    delete_session,
    save_agent_message,
    get_agent_messages
)

from llm_service import stream_llm_response, MODEL_NAME

from chunking import chunk_pages
from embeddings import EmbeddingService
from vector_store import VectorStore

from rag_service import RAGService
from tool_service import chat_with_tools
from agent.agent_runner import run_fintech_agent

# --------------------------------------------------
# SYSTEM CONFIGURATION
# --------------------------------------------------

SYSTEM_MESSAGE = {
    "role": "system",
    "content": (
        "You are a helpful assistant specializing in Java, Spring Boot, "
        "Python, GenAI and fintech. Explain clearly with practical examples."
    )
}

st.set_page_config(
    page_title="LocalAI FinTech Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("LocalAI FinTech Assistant")

st.caption(
    "Intelligent banking assistance, document intelligence "
    "and agentic AI workflows."
)

st.caption(
    f"Powered by local Ollama model: {MODEL_NAME}"
)

st.divider()


# --------------------------------------------------
# CACHED AI SERVICES
# --------------------------------------------------

@st.cache_resource
def get_embedding_service():
    return EmbeddingService()


@st.cache_resource
def get_vector_store():
    return VectorStore()

@st.cache_resource
def get_rag_service():
    return RAGService(
        embedding_service=get_embedding_service(),
        vector_store=get_vector_store()
    )

# --------------------------------------------------
# SESSION INITIALIZATION
# --------------------------------------------------

if "session_id" not in st.session_state:
    saved_sessions = list_sessions()

    if saved_sessions:
        st.session_state.session_id = str(
            saved_sessions[0]["id"]
        )
    else:
        st.session_state.session_id = create_session()

if "messages" not in st.session_state:
    st.session_state.messages = get_messages(
        st.session_state.session_id
    )

if "indexed_documents" not in st.session_state:
    st.session_state.indexed_documents = {}

# Restore persistent LangGraph memory from PostgreSQL.
if "agent_histories" not in st.session_state:
    st.session_state.agent_histories = {}

current_session_id = st.session_state.session_id

if current_session_id not in st.session_state.agent_histories:

    st.session_state.agent_histories[current_session_id] = (
        get_agent_messages(current_session_id)
    )

# --------------------------------------------------
# SIDEBAR - CONVERSATION MANAGEMENT
# --------------------------------------------------

with st.sidebar:

    st.subheader("Conversation Manager")

    # Create a new conversation.
    if st.button(
        "+ New conversation",
        use_container_width=True
    ):
        st.session_state.session_id = create_session()
        st.session_state.messages = []

        st.session_state.agent_histories[
            st.session_state.session_id
        ] = []

        st.rerun()

    st.divider()

    # Display saved conversations.
    saved_sessions = list_sessions()

    st.caption(
        f"Saved conversations ({len(saved_sessions)})"
    )

    for item in saved_sessions:

        sid = str(item["id"])

        title = " ".join(str(item["title"]).split())

        if len(title) > 35:
            title = title[:32].rstrip() + "..."

        message_count = item["message_count"]

        message_label = (
            "1 message" if message_count == 1
            else f"{message_count} messages"
        )

        # Identify the currently selected conversation.
        if sid == st.session_state.session_id:
            label = f"[Current] {title} | {message_label}"
        else:
            label = f"{title} | {message_label}"

        if st.button(
            label,
            key=f"open_{sid}",
            use_container_width=True
        ):
            st.session_state.session_id = sid
            st.session_state.messages = get_messages(sid)

            st.session_state.agent_histories[sid] = (
                get_agent_messages(sid)
            )

            st.rerun()

    st.divider()

    # Delete the currently selected conversation.
    if st.button(
        "Delete current conversation",
        use_container_width=True
    ):
        old_session_id = st.session_state.session_id

        delete_session(old_session_id)

        st.session_state.agent_histories.pop(
            old_session_id,
            None
        )

        st.session_state.session_id = create_session()
        st.session_state.messages = []

        st.session_state.agent_histories[
            st.session_state.session_id
        ] = []

        st.rerun()


# --------------------------------------------------
# CHAT HISTORY DISPLAY
# --------------------------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])



# --------------------------------------------------
# CHAT WITH LOCAL OLLAMA MODEL + RAG
# --------------------------------------------------
chat_mode = st.selectbox(
    "Choose Chatbot Mode",
    options=[
        "Normal Chat",
        "Document RAG",
        "FinTech AI Tools",
        "Agentic FinTech Assistant"
    ],
    index=0
)

prompt = st.chat_input("Ask me anything…")

if prompt:

    # Save user message.
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    save_message(
        st.session_state.session_id,
        "user",
        prompt
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):

        placeholder = st.empty()

        answer = ""
        results = []
        sources = []
        llm_messages = []

        try:

            # --------------------------------------
            # STEP 1: PREPARE THE RESPONSE
            # --------------------------------------

            if chat_mode == "Document RAG":

                with st.spinner("Retrieving document context..."):

                    rag_service = get_rag_service()

                    results = rag_service.retrieve_context(
                        question=prompt,
                        top_k=3
                    )

                if results:

                    llm_messages = rag_service.build_rag_messages(
                        question=prompt,
                        results=results
                    )

                else:

                    answer = (
                        "I could not find sufficient information "
                        "in the uploaded documents. Please upload "
                        "and index a relevant PDF first."
                    )

            elif chat_mode == "FinTech AI Tools":

                with st.spinner("Processing FinTech request..."):

                    answer = chat_with_tools(prompt)

            elif chat_mode == "Agentic FinTech Assistant":

                with st.spinner("LangGraph agent is processing your request..."):

                    # Get memory for the current conversation.
                    current_session_id = st.session_state.session_id

                    conversation_history = (
                        st.session_state.agent_histories[
                            current_session_id
                        ]
                    )

                    agent_result = run_fintech_agent(
                                    prompt,
                                    conversation_history
                    )

                    answer = agent_result["answer"]

                    # Update in-memory agent history.
                    st.session_state.agent_histories[
                    current_session_id
                    ] = agent_result["history"]

                    # Persist only the new user and assistant messages.
                    save_agent_message(
                    current_session_id,
                        "user",
                        prompt
                    )

                    save_agent_message(
                    current_session_id,
                    "assistant",
                    answer
                    )

            else:

                # Existing normal chatbot behavior.
                llm_messages = (
                    [SYSTEM_MESSAGE] +
                    st.session_state.messages
                )

            # --------------------------------------
            # STEP 2: GENERATE RESPONSE
            # --------------------------------------


            if chat_mode not in (
                "FinTech AI Tools",
                "Agentic FinTech Assistant"
            ) and not answer:
                answer_parts = []

                for piece in stream_llm_response(llm_messages):

                    answer_parts.append(piece)

                    placeholder.markdown(
                        "".join(answer_parts) + "▌"
                    )

                answer = "".join(answer_parts)

            # --------------------------------------
            # STEP 3: ADD RAG SOURCE REFERENCES
            # --------------------------------------

            if chat_mode == "Document RAG" and results:

                sources = []

                for result in results:

                    metadata = result.get("metadata", {})

                    source = metadata.get("source", "Unknown")
                    page = metadata.get("page", "Unknown")

                    reference = f"- {source}, Page {page}"

                    if reference not in sources:
                        sources.append(reference)

                if sources:

                    answer += "\n\n"

            # --------------------------------------
            # STEP 4: DISPLAY AND SAVE RESPONSE
            # --------------------------------------

            placeholder.markdown(answer)

             # --------------------------------------
            # AGENT EXECUTION TRACE
            # --------------------------------------

            if chat_mode == "Agentic FinTech Assistant":

                execution_records = agent_result.get(
                    "tool_execution_results",
                    []
                )

                tool_calls_count = agent_result.get(
                    "tool_calls_count",
                    0
                )

                workflow_status = agent_result.get(
                    "workflow_status",
                    "unknown"
                )

                with st.expander(
                    "Agent Execution Trace",
                    expanded=True
                ):

                    st.markdown(
                        f"**Workflow status:** `{workflow_status}`"
                    )

                    st.markdown(
                        f"**Total tool calls:** `{tool_calls_count}`"
                    )

                    st.markdown("**Tool execution details**")

                    if execution_records:

                        for index, record in enumerate(
                            execution_records,
                            start=1
                        ):

                            tool_name = record.get(
                                "tool_name",
                                "Unknown tool"
                            )

                            execution_status = record.get(
                                "status",
                                "unknown"
                            )

                            st.write(
                                f"{index}. `{tool_name}` — "
                                f"**{execution_status.upper()}**"
                            )

                    else:

                        st.info(
                            "No tools were executed for this request."
                        )

            if chat_mode == "Document RAG" and sources:
                with st.expander("Document sources", expanded=False):
                    for source in sources:
                        st.markdown(source)

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

            save_message(
                st.session_state.session_id,
                "assistant",
                answer
            )

        except Exception:

            placeholder.error(
                "We couldn't process your request right now. "
                "Please try again. If the issue continues, "
                "check the application logs."
            )

# --------------------------------------------------
# PDF UPLOAD AND DOCUMENT INDEXING
# --------------------------------------------------

st.divider()

st.subheader("📄 Document Knowledge Base")

st.write(
    "Upload a PDF and index its contents for semantic search."
)

uploaded_pdf = st.file_uploader(
    "Upload a PDF",
    type=["pdf"],
    key="pdf_uploader"
)


if uploaded_pdf:

    # Read the uploaded file content.
    pdf_bytes = uploaded_pdf.getvalue()

    # Generate a stable ID based on file contents.
    document_id = hashlib.sha256(
        pdf_bytes
    ).hexdigest()

    source_name = uploaded_pdf.name

    st.write(f"**Selected document:** {source_name}")

    try:

        # ------------------------------------------
        # STEP 1: PDF EXTRACTION
        # ------------------------------------------

        pages = extract_pdf_text(uploaded_pdf)

        st.write(
            f"Extracted text from {len(pages)} pages."
        )

        if not pages:

            st.warning(
                "No readable text was found in this PDF. "
                "It may be a scanned document requiring OCR."
            )

        else:

            extracted = "\n\n".join(
                f"[Page {p['page']}]\n{p['text']}"
                for p in pages
            )

            with st.expander("Preview extracted PDF text"):

                st.text_area(
                    "Extraction preview",
                    extracted,
                    height=250
                )


            # --------------------------------------
            # STEP 2: INDEX DOCUMENT
            # --------------------------------------

            vector_store = get_vector_store()

            already_indexed = vector_store.document_exists(
                document_id
            )


            if already_indexed:

                matching_document = next(
                    (
                        document
                        for document in vector_store.list_documents()
                        if document.get("document_id") == document_id
                    ),
                    None
                )

                st.success(
                    f"{source_name} is already indexed "
                    "in the persistent vector database."
                )

                if matching_document:
                    st.caption(
                        f"Existing indexed chunks: "
                        f"{matching_document['chunk_count']}"
                    )


            elif st.button(
                "Index PDF in Vector Database",
                type="primary"
            ):

                progress_text = st.empty()
                progress_bar = st.progress(0)

                try:

                    # STEP 1: Generate text chunks.

                    progress_text.info(
                        "Step 1/4: Splitting document into text chunks..."
                    )

                    chunks = chunk_pages(
                        pages,
                        chunk_size=1000,
                        overlap=200,
                        source=source_name
                    )

                    if not chunks:

                        progress_bar.empty()
                        progress_text.empty()

                        st.warning(
                            "No text chunks were generated."
                        )

                    else:

                        progress_bar.progress(25)

                        # STEP 2: Assign stable document IDs.

                        progress_text.info(
                            "Step 2/4: Preparing document metadata..."
                        )

                        for chunk in chunks:

                            chunk["id"] = (
                                f"{document_id[:16]}-"
                                f"{chunk['id']}"
                            )

                            chunk["metadata"]["document_id"] = (
                                document_id
                            )

                        chunk_texts = [
                            chunk["text"]
                            for chunk in chunks
                        ]

                        progress_bar.progress(40)

                        # STEP 3: Generate embeddings.

                        progress_text.info(
                            "Step 3/4: Generating embeddings..."
                        )

                        embedding_service = (
                            get_embedding_service()
                        )

                        embeddings = (
                            embedding_service.generate_embeddings(
                                chunk_texts
                            )
                        )

                        if len(embeddings) != len(chunks):
                            raise ValueError(
                                "The number of embeddings does "
                                "not match the number of chunks."
                            )

                        progress_bar.progress(75)

                        # STEP 4: Store in ChromaDB.

                        progress_text.info(
                            "Step 4/4: Saving document to ChromaDB..."
                        )

                        vector_store = get_vector_store()

                        vector_store.upsert_chunks(
                            chunks,
                            embeddings
                        )

                        progress_bar.progress(100)

                        # Save indexing information.

                        st.session_state.indexed_documents[
                            document_id
                        ] = {
                            "filename": source_name,
                            "chunk_count": len(chunks)
                        }

                        progress_text.success(
                            "Document indexing completed successfully!"
                        )

                        st.success(
                            f"Successfully indexed {source_name}."
                        )

                        # Display indexing summary.

                        st.subheader("Indexing Summary")

                        col1, col2, col3 = st.columns(3)

                        col1.metric(
                            "Pages extracted",
                            len(pages)
                        )

                        col2.metric(
                            "Text chunks",
                            len(chunks)
                        )

                        col3.metric(
                            "Embedding dimensions",
                            384
                        )

                        st.caption(
                            f"Generated embeddings: {len(embeddings)}"
                        )

                        st.caption(
                            "Storage status: Successfully saved to ChromaDB."
                        )

                        st.caption(
                            "Total chunks in vector database: "
                            f"{vector_store.get_total_chunks()}"
                        )

                except Exception:

                    progress_bar.empty()
                    progress_text.empty()

                    st.error(
                        "Document indexing failed. "
                        "Please try again. If the problem continues, "
                        "check the application logs."
                    )


    except Exception:

        st.error(
            "Document processing failed. "
            "Please check the uploaded PDF and try again. "
            "If the problem continues, check the application logs."
        )

# --------------------------------------------------
# INDEXED DOCUMENT LIBRARY
# --------------------------------------------------

st.divider()

st.subheader("Indexed Documents")

vector_store = get_vector_store()
indexed_documents = vector_store.list_documents()

if indexed_documents:

    total_documents = len(indexed_documents)

    total_chunks = sum(
        document["chunk_count"]
        for document in indexed_documents
    )

    st.caption(
        f"{total_documents} document(s) available "
        "in the persistent vector database."
    )

    metric_col1, metric_col2 = st.columns(2)

    metric_col1.metric(
        "Total documents",
        total_documents
    )

    metric_col2.metric(
        "Total indexed chunks",
        total_chunks
    )

    for document in indexed_documents:

        with st.container(border=True):

            col1, col2 = st.columns([3, 1])

            with col1:

                st.markdown(
                    f"**{document['filename']}**"
                )

                document_id = document.get("document_id")

                if document_id:
                    st.caption(
                        f"Document ID: {document_id[:16]}..."
                    )
                else:
                    st.caption(
                        "Existing document (legacy metadata)"
                    )

            with col2:

                st.metric(
                    "Indexed chunks",
                    document["chunk_count"]
                )

else:

    st.info(
        "No documents found in the vector database. "
        "Upload and index a PDF to get started."
    )



# --------------------------------------------------
# SEMANTIC SEARCH FROM STREAMLIT
# --------------------------------------------------

st.divider()

st.subheader("🔎 Search Your Uploaded Documents")

st.write(
    "Ask a question and retrieve relevant information "
    "from documents stored in ChromaDB."
)

search_question = st.text_input(
    "Enter your document-related question",
    placeholder="Example: How can a customer transfer money?"
)

top_k = st.slider(
    "Number of matching chunks",
    min_value=1,
    max_value=5,
    value=3
)

if st.button("Search Documents", type="primary"):

    if not search_question.strip():

        st.warning("Please enter a question.")

    else:

        try:

            with st.spinner("Searching document knowledge base..."):

                # Generate query embedding.
                embedding_service = get_embedding_service()

                query_embedding = (
                    embedding_service.generate_embedding(
                        search_question
                    )
                )

                # Search ChromaDB.
                vector_store = get_vector_store()

                results = vector_store.search(
                    query_embedding,
                    top_k=top_k
                )

            if not results:

                st.warning(
                    "No indexed document chunks were found. "
                    "Please upload and index a PDF first."
                )

            else:

                st.success(
                    f"Found {len(results)} relevant document chunks."
                )

                for index, result in enumerate(results, start=1):

                    metadata = result["metadata"]

                    with st.expander(
                        f"Result {index} | "
                        f"Page {metadata.get('page', 'Unknown')}"
                    ):

                        st.markdown("**Source document:**")

                        st.write(
                            metadata.get("source", "Unknown")
                        )

                        st.markdown("**Retrieved content:**")

                        st.write(result["text"])

                        st.markdown("**Chunk ID:**")

                        st.code(result["id"])

                        st.markdown("**Cosine distance:**")

                        st.write(
                            round(result["distance"], 4)
                        )

        except Exception as exc:

            st.error(
                f"Document search failed: {exc}"
            )
