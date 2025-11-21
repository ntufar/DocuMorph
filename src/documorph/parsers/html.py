from typing import Union, IO, List
from pathlib import Path
try:
    from bs4 import BeautifulSoup, Tag, NavigableString
except ImportError:
    BeautifulSoup = None
    Tag = None
    NavigableString = None

from ..ir.elements import (
    Document, Section, Paragraph, Heading, ListElement, ListItem,
    BlockQuote, CodeBlock, ThematicBreak, Text, Link, Image, Element,
    Table, TableRow, TableCell
)
from ..ir.styles import TextStyle
from .base import BaseParser

class HTMLParser(BaseParser):
    def parse(self, input_data: Union[str, Path, IO]) -> Document:
        content = ""
        if isinstance(input_data, (str, Path)) and Path(str(input_data)).exists():
            with open(input_data, "r", encoding="utf-8") as f:
                content = f.read()
        elif hasattr(input_data, "read"):
            content = input_data.read()
        else:
            content = str(input_data)

        soup = BeautifulSoup(content, "html.parser")
        return self._soup_to_ir(soup)

    def _soup_to_ir(self, soup: BeautifulSoup) -> Document:
        doc = Document()
        if soup.body:
            self._process_children(soup.body, doc)
        else:
            self._process_children(soup, doc)
        return doc

    def _process_children(self, tag: Tag, parent: Element):
        for child in tag.children:
            if isinstance(child, NavigableString):
                text = str(child)
                if text.strip(): # Ignore whitespace-only text nodes between blocks?
                    # Ideally we should preserve significant whitespace but ignore formatting whitespace.
                    # For now, let's include it if it's not just newlines/spaces between blocks.
                    # But inside paragraphs, text is important.
                    # If parent is a block element that can contain text (Paragraph, Heading, ListItem), add it.
                    if isinstance(parent, (Paragraph, Heading, ListItem, Link, TableCell)):
                         parent.children.append(Text(content=text))
                continue
            
            if not isinstance(child, Tag):
                continue

            if child.name in ["h1", "h2", "h3", "h4", "h5", "h6"]:
                level = int(child.name[1])
                heading = Heading(level=level)
                self._process_children(child, heading)
                parent.children.append(heading)
            
            elif child.name == "p":
                p = Paragraph()
                self._process_children(child, p)
                parent.children.append(p)
            
            elif child.name == "ul":
                l = ListElement(ordered=False)
                self._process_children(child, l)
                parent.children.append(l)
            
            elif child.name == "ol":
                l = ListElement(ordered=True)
                self._process_children(child, l)
                parent.children.append(l)
            
            elif child.name == "li":
                li = ListItem()
                self._process_children(child, li)
                parent.children.append(li)
            
            elif child.name == "blockquote":
                bq = BlockQuote()
                self._process_children(child, bq)
                parent.children.append(bq)
            
            elif child.name == "pre":
                # Check for code inside pre
                code_tag = child.find("code")
                content = code_tag.get_text() if code_tag else child.get_text()
                code = CodeBlock(content=content)
                parent.children.append(code)
            
            elif child.name == "hr":
                parent.children.append(ThematicBreak())
            
            elif child.name == "a":
                link = Link(url=child.get("href", ""), title=child.get("title"), content=[])
                self._process_children(child, link)
                parent.children.append(link)
            
            elif child.name == "img":
                img = Image(
                    src=child.get("src", ""),
                    alt=child.get("alt", ""),
                    title=child.get("title")
                )
                parent.children.append(img)
            
            elif child.name in ["strong", "b"]:
                self._process_inline_style(child, parent, TextStyle(bold=True))
            
            elif child.name in ["em", "i"]:
                self._process_inline_style(child, parent, TextStyle(italic=True))
            
            elif child.name == "code":
                self._process_inline_style(child, parent, TextStyle(code=True))
            
            elif child.name == "br":
                parent.children.append(Text(content="\n"))
                
            elif child.name == "table":
                table = Table()
                self._process_children(child, table)
                parent.children.append(table)
                
            elif child.name == "tr":
                row = TableRow()
                self._process_children(child, row)
                parent.children.append(row)
                
            elif child.name in ["td", "th"]:
                cell = TableCell(header=(child.name == "th"))
                self._process_children(child, cell)
                parent.children.append(cell)
            
            else:
                # Fallback: process children and append to parent
                # This handles div, span, etc. by flattening them into the current parent
                self._process_children(child, parent)

    def _process_inline_style(self, tag: Tag, parent: Element, style: TextStyle):
        # This is a simplification. Ideally we need to wrap children in Text nodes with this style.
        # But since our IR Text node has a style attribute, we need to apply this style to all text descendants.
        # This recursion is tricky with the current IR structure where Text nodes are leaves.
        # We'll traverse the children of this tag, and for every Text node generated, we merge the style.
        
        temp_container = Paragraph() # Dummy container
        self._process_children(tag, temp_container)
        
        for child in temp_container.children:
            if isinstance(child, Text):
                # Merge styles
                new_style = TextStyle(
                    bold=child.style.bold or style.bold,
                    italic=child.style.italic or style.italic,
                    code=child.style.code or style.code
                )
                child.style = new_style
            parent.children.append(child)
