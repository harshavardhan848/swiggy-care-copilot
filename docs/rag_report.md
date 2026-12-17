# RAG Report

The section chunker returns 12 P01-P12 chunks. The fixed-size chunker cuts the handbook in 200-character segments. Fixed chunks can begin or end mid-sentence or mid-word, so they may lose policy headers or split terms and therefore retrieve less reliable evidence than section chunks.

Cosine similarity is implemented with dot product divided by vector magnitudes and matches the sklearn implementation within 1e-6.

Retrieval uses a 384-dimensional sentence embedding. The deterministic fallback embedding is used only if the public model cannot be downloaded; normal runs use all-MiniLM-L6-v2.

RAG is preferable to retraining for policies that change because policy thresholds and timelines can be edited in one handbook and retrieved immediately. A trained model is better for refund-risk prediction in Part B or ticket classification in Part C because those tasks learn a mapping from historical features or language to a category.
