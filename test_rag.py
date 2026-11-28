import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS

load_dotenv(override=True)

# Locate PDF
pdf_path = None
for candidate in [
    "Apex_Digital_Banking_Platform_Guide.pdf",
    "Apex_Digital_Banking_Platform_Guide_2026.pdf",
    "DigitalBanking_RAG/Apex_Digital_Banking_Platform_Guide.pdf",
    "DigitalBanking_RAG/Apex_Digital_Banking_Platform_Guide_2026.pdf"
]:
    if os.path.exists(candidate):
        pdf_path = candidate
        break

print("Using PDF:", pdf_path)
loader = PyPDFLoader(pdf_path)
pages = loader.load()
for i, p in enumerate(pages):
    p.metadata["page"] = i + 1
    p.metadata["title"] = f"Apex Guide Page {i + 1}"

splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
chunks = splitter.split_documents(pages)
print(f"Loaded {len(pages)} pages -> created {len(chunks)} chunks.")

# Test with HuggingFace embeddings
from langchain_community.embeddings import HuggingFaceEmbeddings
emb = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
vectorstore = FAISS.from_documents(chunks, emb)

query = "How is interest calculated and posted on the High-Yield Savings Account?"
results = vectorstore.similarity_search_with_score(query, k=2)
print(f"\nQuery: {query}")
for i, (doc, score) in enumerate(results):
    print(f"[Match {i+1}] (Page {doc.metadata['page']}, Score: {score:.4f}):")
    print(doc.page_content[:200] + "...\n")
