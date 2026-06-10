import numpy as np
from services.embeddings import get_embedding

def calculate_match_score(resume_text: str, jd_text: str) -> float:
    res_emb = get_embedding(resume_text)
    jd_emb = get_embedding(jd_text)

    dot_product = np.dot(res_emb, jd_emb)
    norm_res = np.linalg.norm(res_emb)
    norm_jd = np.linalg.norm(jd_emb)

    if norm_res == 0 or norm_jd == 0:
        return 0.0

    similarity = dot_product / (norm_res * norm_jd)
    score = max(0.0, min(100.0, float(similarity * 100)))
    return round(score, 2)
