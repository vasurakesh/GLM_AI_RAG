# services/chunking/strategies.py
import re
from typing import List

class RecursiveChunker:
    """
    Splits text recursively by paragraphs, then lines, then sentences, then words.
    Approximates token counts using 1 token ≈ 4 characters.
    """
    def __init__(self, chunk_size_tokens: int = 1024, overlap_tokens: int = 150):
        self.chunk_size = chunk_size_tokens * 4  # Convert tokens to chars
        self.overlap = overlap_tokens * 4        # Convert overlap to chars
        self.separators = ["\n\n", "\n", ". ", " ", ""]

    def split(self, text: str) -> List[str]:
        if not text or not text.strip():
            return []

        final_chunks = []
        # Start with the whole text
        splits = self._split_text_with_separators(text, self.separators)

        current_chunk = []
        current_length = 0

        for split in splits:
            split_len = len(split)
            
            # If a single split is larger than chunk size, force split it by space
            if split_len > self.chunk_size:
                if current_chunk:
                    final_chunks.append("".join(current_chunk).strip())
                    current_chunk = []
                    current_length = 0
                # Force split large text
                words = split.split(' ')
                temp_chunk = []
                temp_len = 0
                for word in words:
                    if temp_len + len(word) + 1 > self.chunk_size and temp_chunk:
                        final_chunks.append(" ".join(temp_chunk).strip())
                        # Handle overlap
                        overlap_words = []
                        overlap_len = 0
                        for w in reversed(temp_chunk):
                            if overlap_len + len(w) + 1 > self.overlap:
                                break
                            overlap_words.insert(0, w)
                            overlap_len += len(w) + 1
                        temp_chunk = overlap_words + [word]
                        temp_len = overlap_len + len(word) + 1
                    else:
                        temp_chunk.append(word)
                        temp_len += len(word) + 1
                if temp_chunk:
                    current_chunk = temp_chunk
                    current_length = temp_len
                continue

            # If adding this split exceeds chunk size, save current chunk
            if current_length + split_len > self.chunk_size and current_chunk:
                final_chunks.append("".join(current_chunk).strip())
                # Calculate overlap
                overlap_text = "".join(current_chunk)
                overlap_text = overlap_text[-self.overlap:] if len(overlap_text) > self.overlap else overlap_text
                current_chunk = [overlap_text, split]
                current_length = len(overlap_text) + split_len
            else:
                current_chunk.append(split)
                current_length += split_len

        if current_chunk:
            final_chunks.append("".join(current_chunk).strip())

        # Clean up empty chunks
        return [c for c in final_chunks if c and len(c) > 20] # Ignore tiny chunks

    def _split_text_with_separators(self, text: str, separators: List[str]) -> List[str]:
        final_splits = []
        current_separator = separators[0]
        
        # FIX: Python throws ValueError if you split by an empty string.
        # If the separator is empty, we split character by character.
        if current_separator == "":
            splits = list(text)
        else:
            splits = text.split(current_separator)
        
        for s in splits:
            if not s.strip():
                continue
            if len(separators) > 1:
                # Recurse to try the next separator
                final_splits.extend(self._split_text_with_separators(s, separators[1:]))
            else:
                final_splits.append(s)
        return final_splits