# services/rag/context_builder.py
from typing import List, Dict

class ContextBuilder:
    def __init__(self, prompt_template: str = None):
        # Default enterprise prompt if none provided
        self.prompt_template = prompt_template or """
You are an enterprise knowledge assistant.
Answer only using the supplied context.
If the answer is unavailable in the context, respond that the information is not found in the knowledge base.
Never hallucinate or make up information.
Always cite the source using the format [Source X] at the end of the sentence.

Context:
{context}

Question:
{question}

Answer:
"""

    def build_context_string(self, chunks: List[Dict]) -> str:
        """Formats retrieved chunks into a readable string for the LLM."""
        context_str = ""
        for i, chunk in enumerate(chunks):
            metadata = chunk.get('metadata', {})
            file_name = metadata.get('file_name', 'Unknown Document')
            
            context_str += f"[Source {i+1}] (From {file_name}):\n"
            context_str += chunk.get('text', '') + "\n\n"
            
        return context_str.strip()

    def build_system_prompt(self, chunks: List[Dict], question: str) -> str:
        """Injects the context into the prompt template."""
        context_string = self.build_context_string(chunks)
        return self.prompt_template.format(context=context_string, question=question)

    def build_citation_map(self, chunks: List[Dict]) -> Dict[str, Dict]:
        """
        Creates a map so the UI knows what [Source 1] refers to.
        E.g., {"Source 1": {"file_name": "report.pdf", "chunk_id": "uuid-123", "text": "..."}}
        """
        citation_map = {}
        for i, chunk in enumerate(chunks):
            metadata = chunk.get('metadata', {})
            citation_map[f"Source {i+1}"] = {
                "file_name": metadata.get('file_name', 'Unknown'),
                "chunk_id": metadata.get('chunk_id', 'Unknown'),
                "similarity_score": chunk.get('distance', 0.0)
            }
        return citation_map