from typing import Union, IO, Dict, Type, Optional
from pathlib import Path
from ..parsers.base import BaseParser
from ..writers.base import BaseWriter
from ..parsers.markdown import MarkdownParser
from ..parsers.html import HTMLParser
from ..writers.markdown import MarkdownWriter
from ..writers.html import HTMLWriter

from ..parsers.docx import DocxParser
from ..writers.docx import DocxWriter
from ..writers.pdf import PdfWriter

class Converter:
    """
    Main class for converting documents between formats.
    """
    
    def __init__(self):
        self.parsers: Dict[str, Type[BaseParser]] = {
            ".md": MarkdownParser,
            ".markdown": MarkdownParser,
            ".html": HTMLParser,
            ".htm": HTMLParser,
            ".docx": DocxParser,
        }
        self.writers: Dict[str, Type[BaseWriter]] = {
            ".md": MarkdownWriter,
            ".markdown": MarkdownWriter,
            ".html": HTMLWriter,
            ".htm": HTMLWriter,
            ".docx": DocxWriter,
            ".pdf": PdfWriter,
        }

    def convert(self, source: Union[str, Path], target: Union[str, Path], **options) -> None:
        """
        Convert a document from source to target.
        
        Args:
            source: Path to the source file.
            target: Path to the destination file.
            **options: Additional conversion options.
        """
        source_path = Path(source)
        target_path = Path(target)
        
        parser_cls = self._get_parser(source_path)
        writer_cls = self._get_writer(target_path)
        
        if not parser_cls:
            raise ValueError(f"No parser found for {source_path.suffix}")
        if not writer_cls:
            raise ValueError(f"No writer found for {target_path.suffix}")
            
        parser = parser_cls()
        writer = writer_cls()
        
        document = parser.parse(source_path)
        writer.write(document, target_path)

    def _get_parser(self, path: Path) -> Optional[Type[BaseParser]]:
        return self.parsers.get(path.suffix.lower())

    def _get_writer(self, path: Path) -> Optional[Type[BaseWriter]]:
        return self.writers.get(path.suffix.lower())
