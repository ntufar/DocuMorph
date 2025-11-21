from typing import Union, IO
from pathlib import Path
try:
    import docx
    from docx.document import Document as DocxDocument
except ImportError:
    docx = None

from ..ir.elements import (
    Document, Section, Paragraph, Heading, ListElement, ListItem,
    BlockQuote, CodeBlock, ThematicBreak, Text, Link, Image, Element,
    Table, TableRow, TableCell
)
from .base import BaseWriter

class DocxWriter(BaseWriter):
    def write(self, document: Document, output_path: Union[str, Path, IO]) -> None:
        if docx is None:
            raise ImportError("python-docx is required for DOCX writing. Install it with 'pip install python-docx'.")

        doc = docx.Document()
        self._render_element(document, doc)
        
        doc.save(output_path)

    def _render_element(self, element: Element, parent):
        if isinstance(element, Document):
            for child in element.children:
                self._render_element(child, parent)
        
        elif isinstance(element, Heading):
            p = parent.add_heading(level=element.level)
            self._render_children_text(element, p)
        
        elif isinstance(element, Paragraph):
            p = parent.add_paragraph()
            self._render_children_text(element, p)
        
        elif isinstance(element, ListElement):
            style = 'List Number' if element.ordered else 'List Bullet'
            for child in element.children:
                # Assuming child is ListItem
                p = parent.add_paragraph(style=style)
                self._render_children_text(child, p)
        
        elif isinstance(element, BlockQuote):
            # DOCX doesn't have a native blockquote, use Quote style or indentation
            p = parent.add_paragraph(style='Quote')
            self._render_children_text(element, p)
        
        elif isinstance(element, CodeBlock):
            # Use a monospaced style if available, or just text
            p = parent.add_paragraph()
            run = p.add_run(element.content)
            run.font.name = 'Courier New'
        
        elif isinstance(element, Table):
            rows = len(element.rows)
            cols = max(len(row.cells) for row in element.rows) if rows > 0 else 0
            table = parent.add_table(rows=rows, cols=cols)
            table.style = 'Table Grid'
            
            for i, row in enumerate(element.rows):
                for j, cell in enumerate(row.cells):
                    if j < cols:
                        docx_cell = table.cell(i, j)
                        # Recursively render cell content
                        # Note: cell content in IR is list of elements (Paragraphs, etc.)
                        # docx_cell.paragraphs[0] exists by default
                        # We should clear it or append to it?
                        # Let's just append elements to the cell
                        # But cell already has one empty paragraph.
                        docx_cell._element.clear_content() # Clear default paragraph
                        for child in cell.children:
                            self._render_element(child, docx_cell)
        
        elif isinstance(element, Section):
             for child in element.children:
                self._render_element(child, parent)

    def _render_children_text(self, element: Element, paragraph):
        for child in element.children:
            if isinstance(child, Text):
                run = paragraph.add_run(child.content)
                if child.style.bold: run.bold = True
                if child.style.italic: run.italic = True
                if child.style.underline: run.underline = True
                if child.style.strikethrough: run.font.strike = True
            elif isinstance(child, Link):
                # python-docx doesn't support hyperlinks easily without low-level XML manipulation
                # For MVP, just render text
                self._render_children_text(child, paragraph)
            elif isinstance(child, Image):
                # paragraph.add_picture(child.src) # Requires file path
                pass
