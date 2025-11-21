from dataclasses import dataclass, field
from typing import Optional, List

@dataclass
class TextStyle:
    bold: bool = False
    italic: bool = False
    underline: bool = False
    strikethrough: bool = False
    code: bool = False
    color: Optional[str] = None
    background_color: Optional[str] = None
    font_family: Optional[str] = None
    font_size: Optional[str] = None

@dataclass
class ParagraphStyle:
    alignment: Optional[str] = None  # 'left', 'center', 'right', 'justify'
    indentation: int = 0  # level of indentation

@dataclass
class TableStyle:
    border: bool = True
    width: Optional[str] = None
