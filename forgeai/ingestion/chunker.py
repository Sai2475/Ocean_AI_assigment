import re
from typing import List, Dict, Any
from forgeai.ingestion.reader import DocumentPage
from forgeai.llm.schemas import ChunkingParams

class Chunk:
    def __init__(self, chunk_id: str, doc_name: str, page_num: int, text: str, metadata: Dict[str, Any] = None):
        self.chunk_id = chunk_id
        self.doc_name = doc_name
        self.page_num = page_num
        self.text = text.strip()
        self.metadata = metadata or {}

    def to_dict(self) -> Dict[str, Any]:
        return {
            "chunk_id": self.chunk_id,
            "doc_name": self.doc_name,
            "page_num": self.page_num,
            "text": self.text,
            "metadata": self.metadata
        }

class DocumentChunker:
    @staticmethod
    def chunk_documents(pages: List[DocumentPage], params: ChunkingParams) -> List[Chunk]:
        chunks = []
        chunk_counter = 0

        for page in pages:
            raw_text = page.content
            if not raw_text:
                continue

            if params.strategy == "paragraph":
                units = [p.strip() for p in raw_text.split("\n\n") if p.strip()]
            elif params.strategy == "sentence":
                units = [s.strip() for s in re.split(r"(?<=[.!?])\s+", raw_text) if s.strip()]
            else:
                # Fixed length sliding window
                step = max(params.chunk_size - params.chunk_overlap, 100)
                for i in range(0, len(raw_text), step):
                    chunk_counter += 1
                    slice_text = raw_text[i:i + params.chunk_size]
                    chunks.append(Chunk(
                        chunk_id=f"{page.doc_name}#chunk_{chunk_counter}",
                        doc_name=page.doc_name,
                        page_num=page.page_num,
                        text=slice_text
                    ))
                continue

            # Merge units up to chunk_size with overlap
            current_buffer = []
            current_length = 0

            for unit in units:
                if current_length + len(unit) > params.chunk_size and current_buffer:
                    chunk_counter += 1
                    chunk_text = " ".join(current_buffer)
                    chunks.append(Chunk(
                        chunk_id=f"{page.doc_name}#chunk_{chunk_counter}",
                        doc_name=page.doc_name,
                        page_num=page.page_num,
                        text=chunk_text
                    ))
                    # Retain last elements for overlap
                    overlap_buffer = []
                    overlap_len = 0
                    for prev in reversed(current_buffer):
                        if overlap_len + len(prev) <= params.chunk_overlap:
                            overlap_buffer.insert(0, prev)
                            overlap_len += len(prev)
                        else:
                            break
                    current_buffer = overlap_buffer
                    current_length = overlap_len

                current_buffer.append(unit)
                current_length += len(unit)

            if current_buffer:
                chunk_counter += 1
                chunks.append(Chunk(
                    chunk_id=f"{page.doc_name}#chunk_{chunk_counter}",
                    doc_name=page.doc_name,
                    page_num=page.page_num,
                    text=" ".join(current_buffer)
                ))

        return chunks
