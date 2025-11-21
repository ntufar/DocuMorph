from typing import Union, IO, List
from pathlib import Path
try:
    import docx
    from docx.document import Document as DocxDocument
    from docx.text.paragraph import Paragraph as DocxParagraph
    from docx.table import Table as DocxTable
except ImportError:
    docx = None
    DocxDocument = None
    DocxParagraph = None
    DocxTable = None


from ..ir.elements import (
    Document, Section, Paragraph, Heading, ListElement, ListItem,
    BlockQuote, CodeBlock, ThematicBreak, Text, Link, Image, Element,
    Table, TableRow, TableCell
)
from ..ir.styles import TextStyle
from .base import BaseParser

class DocxParser(BaseParser):
    def parse(self, input_data: Union[str, Path, IO]) -> Document:
        if docx is None:
            raise ImportError("python-docx is required for DOCX parsing. Install it with 'pip install python-docx'.")

        if isinstance(input_data, (str, Path)):
            doc = docx.Document(str(input_data))
        else:
            doc = docx.Document(input_data)
        
        return self._docx_to_ir(doc)

    def _docx_to_ir(self, doc: "DocxDocument") -> Document:

        ir_doc = Document()
        
        # python-docx iterates over block-level elements (paragraphs and tables) in document.element.body
        # But the high-level API separates paragraphs and tables. 
        # To preserve order, we need to iterate over child elements of the body.
        
        for element in doc.element.body:
            if element.tag.endswith('p'):
                # It's a paragraph
                # We need to find the high-level Paragraph object wrapping this element
                # This is a bit inefficient, but python-docx doesn't give a unified iterator easily
                # Optimization: Map elements to objects? Or just re-wrap?
                # Re-wrapping is safer if we can.
                # Actually, we can just iterate doc.iter_inner_content() if it existed, but it doesn't.
                
                # Let's try to match by index or just process the XML element directly?
                # Processing XML is complex.
                # Let's iterate doc.paragraphs and doc.tables and sort by their element index?
                pass
        
        # Simpler approach for MVP: Just iterate paragraphs and tables and merge? No, order matters.
        # Let's use the iter_block_items helper if we can find one, or write one.
        
        for block in self._iter_block_items(doc):
            if isinstance(block, DocxParagraph):
                self._process_paragraph(block, ir_doc)
            elif isinstance(block, DocxTable):
                self._process_table(block, ir_doc)
                
        return ir_doc

    def _iter_block_items(self, parent):
        """
        Generate a reference to each paragraph and table child within *parent*,
        in document order. Each returned value is an instance of either Table or
        Paragraph. *parent* would most commonly be a reference to a main
        Document object, but also works for a _Cell object, which itself can
        contain paragraphs and tables.
        """
        if isinstance(parent, DocxDocument):
            parent_elm = parent.element.body
        elif isinstance(parent, docx.table._Cell):
            parent_elm = parent._tc
        else:
            raise ValueError("Something's not right")

        for child in parent_elm.iterchildren():
            if child.tag.endswith('p'):
                yield docx.text.paragraph.Paragraph(child, parent)
            elif child.tag.endswith('tbl'):
                yield docx.table.Table(child, parent)

    def _process_paragraph(self, para: DocxParagraph, parent: Element):
        # Check style for headings
        style_name = para.style.name.lower()
        if style_name.startswith('heading'):
            try:
                level = int(style_name.replace('heading', '').strip())
                heading = Heading(level=level)
                self._process_runs(para, heading)
                parent.children.append(heading)
                return
            except ValueError:
                pass
        
        # Check for list items
        # python-docx doesn't make list detection super easy without checking numbering properties
        # For MVP, we might treat everything else as Paragraph
        # TODO: Detect lists properly
        
        p = Paragraph()
        self._process_runs(para, p)
        parent.children.append(p)

    def _process_runs(self, para: DocxParagraph, parent: Element):
        for run in para.runs:
            style = TextStyle(
                bold=run.bold,
                italic=run.italic,
                underline=run.underline,
                strikethrough=run.font.strike
            )
            parent.children.append(Text(content=run.text, style=style))

    def _process_table(self, table: DocxTable, parent: Element):
        ir_table = Table()
        for row in table.rows:
            ir_row = TableRow()
            for cell in row.cells:
                ir_cell = TableCell()
                # Recursively process cell content
                for block in self._iter_block_items(cell):
                    if isinstance(block, DocxParagraph):
                        self._process_paragraph(block, ir_cell)
                    elif isinstance(block, DocxTable):
                        self._process_table(block, ir_cell)
                ir_row.cells.append(ir_cell)
            ir_table.rows.append(ir_row)
        parent.children.append(ir_table)
