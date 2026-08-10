"""
Layout-aware document parser supporting PDF, Markdown, CSV, and plain text.
Preserves structural tables, section headers, and page numbers.
"""
from dataclasses import dataclass
from typing import List, Optional
import os
import csv
import io
import re

try:
    import fitz  # PyMuPDF
    HAS_PYMUPDF = True
except ImportError:
    HAS_PYMUPDF = False


@dataclass
class DocumentSection:
    page_number: int
    section_header: str
    content: str
    is_table: bool = False


class LayoutAwareParser:
    """
    Extracts structured sections from heterogeneous file formats.
    """

    @classmethod
    def parse(cls, file_bytes: bytes, file_name: str) -> List[DocumentSection]:
        ext = os.path.splitext(file_name)[1].lower()
        if ext == ".pdf":
            return cls.parse_pdf(file_bytes)
        elif ext in [".md", ".markdown"]:
            return cls.parse_markdown(file_bytes.decode("utf-8", errors="replace"))
        elif ext == ".csv":
            return cls.parse_csv(file_bytes.decode("utf-8", errors="replace"))
        else:
            return cls.parse_text(file_bytes.decode("utf-8", errors="replace"))

    @classmethod
    def parse_pdf(cls, file_bytes: bytes) -> List[DocumentSection]:
        sections: List[DocumentSection] = []
        if not HAS_PYMUPDF:
            # Fallback if PyMuPDF not available
            text = file_bytes.decode("utf-8", errors="ignore")
            return cls.parse_text(text)

        doc = fitz.open(stream=file_bytes, filetype="pdf")
        for page_idx in range(len(doc)):
            page_num = page_idx + 1
            page = doc[page_idx]
            text = page.get_text("text")

            # Extract headings by looking for short lines with title casing or capital patterns
            lines = [line.strip() for line in text.split("\n") if line.strip()]
            current_header = f"Page {page_num}"
            current_buffer = []

            for line in lines:
                # Identify header candidates (e.g. "1.1 Introduction", "SECTION 4: SLA")
                is_header = bool(
                    re.match(r"^(\d+(\.\d+)*|[A-Z][A-Z\s0-9]{3,40}|[A-Z][a-zA-Z0-9\s]{2,40}:)$", line)
                    and len(line) < 60
                )
                if is_header and current_buffer:
                    sections.append(DocumentSection(
                        page_number=page_num,
                        section_header=current_header,
                        content="\n".join(current_buffer)
                    ))
                    current_header = line
                    current_buffer = []
                else:
                    current_buffer.append(line)

            if current_buffer:
                sections.append(DocumentSection(
                    page_number=page_num,
                    section_header=current_header,
                    content="\n".join(current_buffer)
                ))

        return sections if sections else [DocumentSection(page_number=1, section_header="Document", content="Empty document")]

    @classmethod
    def parse_markdown(cls, text: str) -> List[DocumentSection]:
        sections: List[DocumentSection] = []
        lines = text.split("\n")
        current_header = "Overview"
        current_buffer = []
        page_est = 1
        line_count = 0

        for line in lines:
            line_count += 1
            if line_count > 50:
                page_est += 1
                line_count = 0

            # Match markdown headings #, ##, ###
            match = re.match(r"^(#{1,6})\s+(.*)$", line)
            if match:
                if current_buffer:
                    sections.append(DocumentSection(
                        page_number=page_est,
                        section_header=current_header,
                        content="\n".join(current_buffer).strip()
                    ))
                    current_buffer = []
                current_header = match.group(2).strip()
            else:
                current_buffer.append(line)

        if current_buffer:
            sections.append(DocumentSection(
                page_number=page_est,
                section_header=current_header,
                content="\n".join(current_buffer).strip()
            ))

        return sections

    @classmethod
    def parse_csv(cls, text: str) -> List[DocumentSection]:
        sections: List[DocumentSection] = []
        f = io.StringIO(text.strip())
        reader = list(csv.reader(f))
        if not reader:
            return sections

        header = reader[0]
        # Format as Markdown table to preserve semantic layout
        md_table_lines = [
            "| " + " | ".join(header) + " |",
            "| " + " | ".join(["---"] * len(header)) + " |"
        ]

        batch_size = 25
        page_num = 1
        for i in range(1, len(reader)):
            row = reader[i]
            # Pad or trim row
            padded_row = [row[j] if j < len(row) else "" for j in range(len(header))]
            md_table_lines.append("| " + " | ".join(padded_row) + " |")

            if i % batch_size == 0 or i == len(reader) - 1:
                sections.append(DocumentSection(
                    page_number=page_num,
                    section_header=f"Tabular Data (Rows {i - len(md_table_lines) + 3} to {i})",
                    content="\n".join(md_table_lines),
                    is_table=True
                ))
                page_num += 1
                md_table_lines = [
                    "| " + " | ".join(header) + " |",
                    "| " + " | ".join(["---"] * len(header)) + " |"
                ]

        return sections

    @classmethod
    def parse_text(cls, text: str) -> List[DocumentSection]:
        paragraphs = text.split("\n\n")
        sections = []
        page_num = 1
        for idx, para in enumerate(paragraphs):
            if not para.strip():
                continue
            if idx > 0 and idx % 4 == 0:
                page_num += 1
            sections.append(DocumentSection(
                page_number=page_num,
                section_header=f"Paragraph {idx + 1}",
                content=para.strip()
            ))
        return sections if sections else [DocumentSection(page_number=1, section_header="General", content=text)]
