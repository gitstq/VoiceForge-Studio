"""
Text Splitter - Intelligent text segmentation for TTS synthesis.

Handles long text by splitting it into manageable chunks,
respecting sentence boundaries, paragraph breaks, and character limits.
"""

import re
from typing import List


class TextSplitter:
    """Intelligent text splitter for TTS synthesis.

    Features:
    - Sentence boundary detection
    - Paragraph-aware splitting
    - Configurable chunk size
    - Preserves punctuation and formatting
    """

    # Sentence-ending punctuation patterns
    SENTENCE_ENDINGS = re.compile(r'(?<=[.!?。！？；;])\s+')
    # Paragraph breaks
    PARAGRAPH_BREAKS = re.compile(r'\n\s*\n')
    # Line breaks
    LINE_BREAKS = re.compile(r'\n')

    def __init__(self, max_chars: int = 2000, respect_sentences: bool = True):
        """Initialize text splitter.

        Args:
            max_chars: Maximum characters per chunk
            respect_sentences: Whether to split at sentence boundaries
        """
        self.max_chars = max_chars
        self.respect_sentences = respect_sentences

    def split(self, text: str) -> List[str]:
        """Split text into chunks suitable for TTS.

        Args:
            text: Input text to split

        Returns:
            List of text chunks
        """
        text = text.strip()
        if not text:
            return []

        # If text fits in one chunk, return as-is
        if len(text) <= self.max_chars:
            return [text]

        # Strategy 1: Split by paragraphs first
        paragraphs = self.PARAGRAPH_BREAKS.split(text)
        if len(paragraphs) <= 1:
            paragraphs = self.LINE_BREAKS.split(text)

        # Merge small paragraphs into chunks
        chunks = []
        current_chunk = ""

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue

            # If single paragraph exceeds max, split by sentences
            if len(para) > self.max_chars and self.respect_sentences:
                sentences = self.SENTENCE_ENDINGS.split(para)
                if len(sentences) <= 1:
                    # No sentence boundaries found, split by comma or mid-sentence
                    sentences = self._split_long_segment(para)

                for sentence in sentences:
                    sentence = sentence.strip()
                    if not sentence:
                        continue

                    if len(current_chunk) + len(sentence) + 1 <= self.max_chars:
                        current_chunk = (current_chunk + " " + sentence).strip()
                    else:
                        if current_chunk:
                            chunks.append(current_chunk)
                        current_chunk = sentence

                        # Handle extremely long sentences
                        if len(current_chunk) > self.max_chars:
                            sub_chunks = self._split_long_segment(current_chunk)
                            chunks.extend(sub_chunks[:-1])
                            current_chunk = sub_chunks[-1] if sub_chunks else ""
            else:
                if len(current_chunk) + len(para) + 2 <= self.max_chars:
                    current_chunk = (current_chunk + "\n" + para).strip()
                else:
                    if current_chunk:
                        chunks.append(current_chunk)
                    current_chunk = para

        if current_chunk:
            chunks.append(current_chunk)

        return chunks

    def _split_long_segment(self, text: str) -> List[str]:
        """Split a long text segment at natural break points.

        Tries commas, semicolons, then hard character limit.

        Args:
            text: Long text segment

        Returns:
            List of sub-chunks
        """
        if len(text) <= self.max_chars:
            return [text]

        chunks = []
        # Try splitting at commas
        comma_pattern = re.compile(r'(?<=[,，、])\s*')
        parts = comma_pattern.split(text)

        current = ""
        for part in parts:
            if len(current) + len(part) + 1 <= self.max_chars:
                current = (current + "," + part).strip(",")
            else:
                if current:
                    chunks.append(current)
                # If still too long, hard split
                if len(part) > self.max_chars:
                    for i in range(0, len(part), self.max_chars):
                        chunk = part[i:i + self.max_chars]
                        if chunk:
                            chunks.append(chunk)
                    current = ""
                else:
                    current = part

        if current:
            chunks.append(current)

        return chunks if chunks else [text]

    @staticmethod
    def estimate_duration(text: str, chars_per_second: float = 5.0) -> float:
        """Estimate speech duration in seconds.

        Args:
            text: Text to estimate
            chars_per_second: Average speaking rate (default: 5.0)

        Returns:
            Estimated duration in seconds
        """
        # Remove whitespace for estimation
        clean_text = re.sub(r'\s+', '', text)
        return len(clean_text) / chars_per_second
