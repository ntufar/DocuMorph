from abc import ABC, abstractmethod
from typing import Union, IO
from pathlib import Path
from ..ir.elements import Document

class BaseParser(ABC):
    """Abstract base class for all document parsers."""

    @abstractmethod
    def parse(self, input_data: Union[str, Path, IO]) -> Document:
        """
        Parse the input data into a Document IR.
        
        Args:
            input_data: File path, file content string, or file-like object.
            
        Returns:
            Document: The intermediate representation of the document.
        """
        pass
