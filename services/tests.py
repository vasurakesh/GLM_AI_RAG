from django.test import TestCase
from services.chunking.strategies import RecursiveChunker

class ChunkingTests(TestCase):
    def setUp(self):
        self.chunker = RecursiveChunker(chunk_size_tokens=100, overlap_tokens=20)
        self.long_text = (
            "Artificial intelligence (AI) is intelligence demonstrated by machines, as opposed to natural intelligence "
            "displayed by animals including humans. AI research has been defined as the field of study of intelligent agents, "
            "which refers to any system that perceives its environment and takes actions that maximize its chance of achieving its goals. "
            "The term artificial intelligence had previously been used to describe machines that mimic and display human cognitive skills "
            "that are associated with the human mind, such as learning and problem-solving. This definition has since been rejected by "
            "major AI researchers who now describe AI in terms of rationality and acting rationally, which does not limit how intelligence can be articulated."
        )

    def test_chunk_length_respected(self):
        """Test that chunks do not significantly exceed target size."""
        chunks = self.chunker.split(self.long_text)
        for chunk in chunks:
            # 100 tokens * 4 chars = 400 chars
            self.assertLessEqual(len(chunk), 450, "Chunk exceeded maximum allowed size!")

    def test_overlap_occurs(self):
        """Test that context is shared between chunks (overlap)."""
        chunks = self.chunker.split(self.long_text)
        if len(chunks) > 1:
            # The end of chunk 1 should appear at the start of chunk 2
            self.assertIn(chunks[0][-50:], chunks[1])

    def test_empty_string_handling(self):
        """Test that empty strings don't crash the chunker."""
        chunks = self.chunker.split("")
        self.assertEqual(chunks, [])