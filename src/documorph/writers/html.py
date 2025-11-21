from typing import Union, IO
from pathlib import Path
import html
from ..ir.elements import (
    Document, Section, Paragraph, Heading, ListElement, ListItem,
    BlockQuote, CodeBlock, ThematicBreak, Text, Link, Image, Element,
    Table, TableRow, TableCell
)
from .base import BaseWriter

class HTMLWriter(BaseWriter):
    def write(self, document: Document, output_path: Union[str, Path, IO]) -> None:
        content = self._render_document(document)
        
        if isinstance(output_path, (str, Path)):
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(content)
        elif hasattr(output_path, "write"):
            output_path.write(content)

    def _render_document(self, document: Document) -> str:
        body_content = self._render_element(document)
        return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Converted Document</title>
</head>
<body>
{body_content}
</body>
</html>"""

    def _render_element(self, element: Element) -> str:
        if isinstance(element, Document):
            return "\n".join(self._render_element(child) for child in element.children)
        
        elif isinstance(element, Heading):
            content = "".join(self._render_element(child) for child in element.children)
            return f"<h{element.level}>{content}</h{element.level}>"
        
        elif isinstance(element, Paragraph):
            content = "".join(self._render_element(child) for child in element.children)
            return f"<p>{content}</p>"
        
        elif isinstance(element, ListElement):
            tag = "ol" if element.ordered else "ul"
            content = "\n".join(self._render_element(child) for child in element.children)
            return f"<{tag}>\n{content}\n</{tag}>"
        
        elif isinstance(element, ListItem):
            content = "".join(self._render_element(child) for child in element.children)
            return f"<li>{content}</li>"
        
        elif isinstance(element, BlockQuote):
            content = "".join(self._render_element(child) for child in element.children)
            return f"<blockquote>{content}</blockquote>"
        
        elif isinstance(element, CodeBlock):
            return f"<pre><code>{html.escape(element.content)}</code></pre>"
        
        elif isinstance(element, ThematicBreak):
            return "<hr>"
        
        elif isinstance(element, Text):
            text = html.escape(element.content)
            if element.style.bold:
                text = f"<strong>{text}</strong>"
            if element.style.italic:
                text = f"<em>{text}</em>"
            if element.style.code:
                text = f"<code>{text}</code>"
            return text
        
        elif isinstance(element, Link):
            content = "".join(self._render_element(child) for child in element.content)
            title_attr = f' title="{html.escape(element.title)}"' if element.title else ""
            return f'<a href="{html.escape(element.url)}"{title_attr}>{content}</a>'
        
        elif isinstance(element, Image):
            title_attr = f' title="{html.escape(element.title)}"' if element.title else ""
            return f'<img src="{html.escape(element.src)}" alt="{html.escape(element.alt)}"{title_attr}>'
            
        elif isinstance(element, Table):
            rows = "\n".join(self._render_element(row) for row in element.rows)
            return f"<table>\n{rows}\n</table>"
            
        elif isinstance(element, TableRow):
            cells = "\n".join(self._render_element(cell) for cell in element.cells)
            return f"<tr>\n{cells}\n</tr>"
            
        elif isinstance(element, TableCell):
            tag = "th" if element.header else "td"
            content = "".join(self._render_element(child) for child in element.children)
            return f"<{tag}>{content}</{tag}>"
        
        elif isinstance(element, Section):
             return "\n".join(self._render_element(child) for child in element.children)

        return ""
