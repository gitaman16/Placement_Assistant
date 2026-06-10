from services.embeddings import get_embedding
from services.faiss_store import vector_store
from services.gemini_service import model

def ask_rag_question(query: str) -> str:
    query_emb = get_embedding(query)
    relevant_chunks = vector_store.search(query_emb, k=4)
    context = "\n---\n".join(relevant_chunks)

    prompt = f"""
    You are a Placement Assistant. Answer the user's question using ONLY the provided context containing their resume and job description. If you don't know, say so.

    Context:
    {context}

    Question: {query}
    """
    response = model.generate_content(prompt)
    return response.text
