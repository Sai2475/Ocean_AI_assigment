import os
import csv
from pathlib import Path
from typing import List, Dict, Any
from pypdf import PdfReader

class DocumentPage:
    def __init__(self, doc_name: str, page_num: int, content: str, metadata: Dict[str, Any] = None):
        self.doc_name = doc_name
        self.page_num = page_num
        self.content = content.strip()
        self.metadata = metadata or {}

class MultiFormatReader:
    @staticmethod
    def read_file(file_path: str) -> List[DocumentPage]:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        ext = path.suffix.lower()
        if ext == ".pdf":
            return MultiFormatReader._read_pdf(path)
        elif ext == ".csv":
            return MultiFormatReader._read_csv(path)
        elif ext in [".txt", ".md"]:
            return MultiFormatReader._read_text(path)
        else:
            # Fallback text reading
            try:
                return MultiFormatReader._read_text(path)
            except Exception:
                return []

    @staticmethod
    def _read_pdf(path: Path) -> List[DocumentPage]:
        pages = []
        try:
            reader = PdfReader(str(path))
            for i, page in enumerate(reader.pages):
                text = page.extract_text() or ""
                if text.strip():
                    pages.append(DocumentPage(doc_name=path.name, page_num=i + 1, content=text))
        except Exception as e:
            print(f"[Warning] Failed to parse PDF {path.name}: {e}")
        return pages

    @staticmethod
    def _read_csv(path: Path) -> List[DocumentPage]:
        # Formats CSV into structured text entries for retrieval
        pages = []
        try:
            with open(path, mode="r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                # Group rows into manageable chunks
                row_strings = []
                for idx, r in enumerate(rows):
                    row_desc = ", ".join([f"{k}: {v}" for k, v in r.items() if v])
                    row_strings.append(f"Row {idx+1}: {row_desc}")
                
                # Chunk every 5 rows into a virtual page with double newlines
                chunk_size = 5
                for i in range(0, len(row_strings), chunk_size):
                    batch = row_strings[i:i+chunk_size]
                    pages.append(DocumentPage(
                        doc_name=path.name,
                        page_num=(i // chunk_size) + 1,
                        content="\n\n".join(batch),
                        metadata={"total_rows": len(rows), "type": "tabular_csv"}
                    ))
        except Exception as e:
            print(f"[Warning] Failed to parse CSV {path.name}: {e}")
        return pages

    @staticmethod
    def _read_text(path: Path) -> List[DocumentPage]:
        try:
            with open(path, mode="r", encoding="utf-8") as f:
                text = f.read()
                return [DocumentPage(doc_name=path.name, page_num=1, content=text)]
        except Exception as e:
            print(f"[Warning] Failed to parse text {path.name}: {e}")
            return []

    @staticmethod
    def read_folder(folder_path: str) -> List[DocumentPage]:
        folder = Path(folder_path)
        if not folder.exists() or not folder.is_dir():
            raise NotADirectoryError(f"Directory not found: {folder_path}")

        all_pages = []
        for file in sorted(folder.iterdir()):
            if file.is_file() and not file.name.startswith("."):
                all_pages.extend(MultiFormatReader.read_file(str(file)))
        return all_pages
