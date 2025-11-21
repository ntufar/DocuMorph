from dataclasses import dataclass, field
from typing import List, Optional, Union, Any
from .styles import TextStyle, ParagraphStyle, TableStyle

@dataclass
class Element:
    """Base class for all IR elements."""
    pass

# --- Inline Elements ---

@dataclass
class Text(Element):
    content: str
    style: TextStyle = field(default_factory=TextStyle)

@dataclass
class Link(Element):
    content: List[Element]  # Can contain Text, Image, etc.
    url: str
    title: Optional[str] = None

@dataclass
class Image(Element):
    src: str
    alt: str
    title: Optional[str] = None
    width: Optional[str] = None
    height: Optional[str] = None

# --- Block Elements ---

@dataclass
class Paragraph(Element):
    children: List[Element] = field(default_factory=list)
    style: ParagraphStyle = field(default_factory=ParagraphStyle)

@dataclass
class Heading(Element):
    level: int  # 1-6
    children: List[Element] = field(default_factory=list)

@dataclass
class CodeBlock(Element):
    content: str
    language: Optional[str] = None

@dataclass
class BlockQuote(Element):
    children: List[Element] = field(default_factory=list)

@dataclass
class ListItem(Element):
    children: List[Element] = field(default_factory=list)

@dataclass
class ListElement(Element):
    ordered: bool
    start: int = 1
    children: List[ListItem] = field(default_factory=list)

@dataclass
class TableCell(Element):
    children: List[Element] = field(default_factory=list)
    header: bool = False
    colspan: int = 1
    rowspan: int = 1

@dataclass
class TableRow(Element):
    cells: List[TableCell] = field(default_factory=list)

@dataclass
class Table(Element):
    rows: List[TableRow] = field(default_factory=list)
    caption: Optional[str] = None
    style: TableStyle = field(default_factory=TableStyle)

@dataclass
class ThematicBreak(Element):
    pass

# --- Document Root ---

@dataclass
class Section(Element):
    children: List[Element] = field(default_factory=list)

@dataclass
class Document(Element):
    children: List[Element] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)
