
import re
import numpy as np
from functools import lru_cache


# =====================================
# 1. LOAD PRETRAINED MODEL
# =====================================

@lru_cache(maxsize=1)
def load_model():

    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    return model


# =====================================
# 2. SPLIT TEXT INTO SENTENCES
# =====================================

def split_text(text):

    if not text:
        return []

    sentences = re.split(
        r"(?<=[.!?])\s+|\n+|;+",
        str(text)
    )

    sentences = [
        sentence.strip()
        for sentence in sentences
        if len(sentence.strip()) > 5
    ]

    return sentences[:40]


# =====================================
# 3. SEMANTIC DIRECTIONAL MATCHING
# =====================================

def semantic_directional_match(requirements, offerings):

    required_sentences = split_text(requirements)

    offered_sentences = split_text(offerings)

    if not required_sentences or not offered_sentences:

        return {
            "score": None,
            "average_similarity": None,
            "matches": []
        }

    model = load_model()

    # Convert requirements into embeddings

    requirement_embeddings = model.encode(
        required_sentences,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    # Convert offerings into embeddings

    offering_embeddings = model.encode(
        offered_sentences,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    # Calculate cosine similarity

    similarity_matrix = (
        requirement_embeddings @ offering_embeddings.T
    )

    # Find best offering for each requirement

    best_indices = np.argmax(
        similarity_matrix,
        axis=1
    )

    best_scores = np.max(
        similarity_matrix,
        axis=1
    )

    # Strict relevance threshold

    min_similarity = 0.45
    max_similarity = 0.75

    # Convert similarities to preliminary scores

    calibrated_scores = np.clip(
        (best_scores - min_similarity)
        / (max_similarity - min_similarity)
        * 100,
        0,
        100
    )

    overall_score = float(
        np.mean(calibrated_scores)
    )

    average_similarity = float(
        np.mean(best_scores)
    )

    # Store meaningful sentence matches

    matches = []

    for index, similarity in enumerate(best_scores):

        if similarity >= min_similarity:

            matches.append({

                "requirement": required_sentences[index],

                "offering": offered_sentences[
                    best_indices[index]
                ],

                "similarity": round(
                    float(similarity), 3
                )

            })

    matches.sort(
        key=lambda x: x["similarity"],
        reverse=True
    )

    return {

        "score": round(overall_score, 2),

        "average_similarity": round(
            average_similarity, 3
        ),

        "matches": matches[:5]

    }
