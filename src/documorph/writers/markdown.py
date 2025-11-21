from typing import Union, IO
from pathlib import Path
from ..ir.elements import (
    Document, Section, Paragraph, Heading, ListElement, ListItem,
    BlockQuote, CodeBlock, ThematicBreak, Text, Link, Image, Element
)
from .base import BaseWriter

class MarkdownWriter(BaseWriter):
    def write(self, document: Document, output_path: Union[str, Path, IO]) -> None:
        content = self._render_element(document)
        
        if isinstance(output_path, (str, Path)):
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(content)
        elif hasattr(output_path, "write"):
            output_path.write(content)

    def _render_element(self, element: Element, depth: int = 0) -> str:
        if isinstance(element, Document):
            return "\n\n".join(self._render_element(child) for child in element.children)
        
        elif isinstance(element, Heading):
            prefix = "#" * element.level
            content = "".join(self._render_element(child) for child in element.children)
            return f"{prefix} {content}"
        
        elif isinstance(element, Paragraph):
            return "".join(self._render_element(child) for child in element.children)
        
        elif isinstance(element, ListElement):
            items = []
            for i, child in enumerate(element.children):
                marker = f"{element.start + i}." if element.ordered else "-"
                # Indent subsequent lines of the item
                item_content = self._render_element(child, depth + 1)
                # Naive indentation for now, ideally we'd indent all lines
                items.append(f"{'  ' * depth}{marker} {item_content.lstrip()}")
            return "\n".join(items)
        
        elif isinstance(element, ListItem):
            return "".join(self._render_element(child) for child in element.children)
        
        elif isinstance(element, BlockQuote):
            content = "".join(self._render_element(child) for child in element.children)
            return "\n".join(f"> {line}" for line in content.splitlines())
        
        elif isinstance(element, CodeBlock):
            lang = element.language or ""
            return f"```{lang}\n{element.content}\n```"
        
        elif isinstance(element, ThematicBreak):
            return "---"
        
        elif isinstance(element, Text):
            text = element.content
            if element.style.bold:
                text = f"**{text}**"
            if element.style.italic:
                text = f"*{text}*"
            if element.style.code:
                text = f"`{text}`"
            return text
        
        elif isinstance(element, Link):
            text = "".join(self._render_element(child) for child in element.content)
            url = element.url
            title = f' "{element.title}"' if element.title else ""
            return f"[{text}]({url}{title})"
        
        elif isinstance(element, Image):
            title = f' "{element.title}"' if element.title else ""
            return f"![{element.alt}]({element.src}{title})"
        
        elif isinstance(element, Section):
             return "\n\n".join(self._render_element(child) for child in element.children)

        return ""
