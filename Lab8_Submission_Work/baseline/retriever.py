import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

class Retriever:
    def __init__(self, encoder):
        self.encoder = encoder
        self.tools = None
        self.tool_embeddings = None

    def encode_tools(self, tools):
        self.tools = tools
        tool_texts = [
            f"{t.tool_name}. {t.tool_description}"
            for t in tools
        ]

        self.tool_embeddings = self.encoder.encode(tool_texts)

    def encode_query(self, query):
        return self.encoder.encode([query])[0]

    def retrieve(self, query, top_k=5):
        query_embedding = self.encode_query(query)

        #similarities = np.dot(self.tool_embeddings, query_embedding)
        similarities = cosine_similarity([query_embedding],self.tool_embeddings)[0]
        top_k_indices = np.argsort(similarities)[::-1][:top_k]

        results = []
        for i in top_k_indices:
            tool = self.tools[i]
            results.append({
                "tool_name": tool.tool_name,
                "tool_description": tool.tool_description
            })

        return {
            "query": query,
            "top_k_tools": results
        }