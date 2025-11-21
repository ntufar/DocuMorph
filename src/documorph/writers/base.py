from abc import ABC, abstractmethod
from typing import Union, IO
from pathlib import Path
from ..ir.elements import Document

class BaseWriter(ABC):
    """Abstract base class for all document writers."""

    @abstractmethod
    def write(self, document: Document, output_path: Union[str, Path, IO]) -> None:
        """
        Write the Document IR to the output destination.
        
        Args:
            document: The intermediate representation of the document.
            output_path: File path or file-like object to write to.
        """
        pass
