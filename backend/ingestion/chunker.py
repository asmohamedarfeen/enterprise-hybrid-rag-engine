"""
Hierarchical text chunker preserving section context and markdown tables.
"""
from dataclasses import dataclass
from typing import List
from backend.ingestion.parser import DocumentSection


@dataclass
class ProcessedChunk:
    chunk_index: int
    page_number: int
    section_header: str
    text: str


class HierarchicalChunker:
    """
    Chunks document sections into semantic ~512 token / ~400 word chunks with 15% overlap,
    never bisecting tables and maintaining section context prefixes.
    """
    def __init__(self, target_chunk_words: int = 250, overlap_words: int = 35):
        self.target_chunk_words = target_chunk_words
        self.overlap_words = overlap_words

    def chunk_sections(self, sections: List[DocumentSection]) -> List[ProcessedChunk]:
        all_chunks: List[ProcessedChunk] = []
        chunk_idx = 0

        for section in sections:
            content = section.content.strip()
            if not content:
                continue

            # Tables should not be split across words if possible
            if section.is_table or "|---|" in content or (content.startswith("|") and content.count("\n|") > 2):
                all_chunks.append(ProcessedChunk(
                    chunk_index=chunk_idx,
                    page_number=section.page_number,
                    section_header=section.section_header,
                    text=f"[Section: {section.section_header}]\n{content}"
                ))
                chunk_idx += 1
                continue

            # Split by words
            words = content.split()
            if len(words) <= self.target_chunk_words:
                all_chunks.append(ProcessedChunk(
                    chunk_index=chunk_idx,
                    page_number=section.page_number,
                    section_header=section.section_header,
                    text=f"[Section: {section.section_header}]\n{content}"
                ))
                chunk_idx += 1
            else:
                # Sliding window chunking
                start = 0
                step = self.target_chunk_words - self.overlap_words
                while start < len(words):
                    end = min(start + self.target_chunk_words, len(words))
                    chunk_slice = " ".join(words[start:end])
                    all_chunks.append(ProcessedChunk(
                        chunk_index=chunk_idx,
                        page_number=section.page_number,
                        section_header=section.section_header,
                        text=f"[Section: {section.section_header}]\n{chunk_slice}"
                    ))
                    chunk_idx += 1
                    if end == len(words):
                        break
                    start += step

        return all_chunks
