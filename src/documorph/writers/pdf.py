from typing import Union, IO
from pathlib import Path
try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph as RLParagraph, Spacer, Table as RLTable, TableStyle, Image as RLImage, ListFlowable, ListItem as RLListItem
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
except ImportError:
    SimpleDocTemplate = None

from ..ir.elements import (
    Document, Section, Paragraph, Heading, ListElement, ListItem,
    BlockQuote, CodeBlock, ThematicBreak, Text, Link, Image, Element,
    Table, TableRow, TableCell
)
from .base import BaseWriter

class PdfWriter(BaseWriter):
    def write(self, document: Document, output_path: Union[str, Path, IO]) -> None:
        if SimpleDocTemplate is None:
            raise ImportError("reportlab is required for PDF writing. Install it with 'pip install reportlab'.")

        if isinstance(output_path, (str, Path)):
            doc = SimpleDocTemplate(str(output_path), pagesize=letter)
        else:
            doc = SimpleDocTemplate(output_path, pagesize=letter)
            
        story = self._build_story(document)
        doc.build(story)

    def _build_story(self, element: Element) -> list:
        story = []
        styles = getSampleStyleSheet()
        
        if isinstance(element, Document):
            for child in element.children:
                story.extend(self._build_story(child))
        
        elif isinstance(element, Heading):
            style_name = f'Heading{min(element.level, 6)}'
            text = self._render_inline(element)
            story.append(RLParagraph(text, styles[style_name]))
        
        elif isinstance(element, Paragraph):
            text = self._render_inline(element)
            story.append(RLParagraph(text, styles['Normal']))
            story.append(Spacer(1, 12))
        
        elif isinstance(element, ListElement):
            items = []
            for child in element.children:
                # Assuming child is ListItem
                item_content = self._build_story(child) # Returns list of flowables
                # ListFlowable expects list of flowables per item? Or list of Paragraphs?
                # Actually ListFlowable is tricky. simpler to use bullet/number chars in Paragraphs for MVP?
                # Or use ListFlowable properly.
                # Let's try to extract the text from the first paragraph of the item
                if item_content and isinstance(item_content[0], RLParagraph):
                    items.append(RLListItem(item_content[0], bulletColor=colors.black))
                else:
                    # Fallback
                    pass
            
            bullet_type = '1' if element.ordered else 'bullet'
            story.append(ListFlowable(items, bulletType=bullet_type))
        
        elif isinstance(element, ListItem):
             for child in element.children:
                story.extend(self._build_story(child))

        elif isinstance(element, CodeBlock):
            style = ParagraphStyle('Code', parent=styles['Normal'], fontName='Courier', backColor=colors.lightgrey)
            text = element.content.replace('\n', '<br/>')
            story.append(RLParagraph(text, style))
            story.append(Spacer(1, 12))
            
        elif isinstance(element, Table):
            data = []
            for row in element.rows:
                row_data = []
                for cell in row.cells:
                    cell_content = self._build_story(cell) # List of flowables
                    row_data.append(cell_content)
                data.append(row_data)
            
            if data:
                t = RLTable(data)
                t.setStyle(TableStyle([
                    ('GRID', (0,0), (-1,-1), 1, colors.black),
                    ('VALIGN', (0,0), (-1,-1), 'TOP'),
                ]))
                story.append(t)
                story.append(Spacer(1, 12))

        elif isinstance(element, TableCell):
             for child in element.children:
                story.extend(self._build_story(child))
                
        elif isinstance(element, Section):
             for child in element.children:
                story.extend(self._build_story(child))

        return story

    def _render_inline(self, element: Element) -> str:
        text = ""
        for child in element.children:
            if isinstance(child, Text):
                content = child.content
                # Escape XML characters? ReportLab uses XML-like syntax
                content = content.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                
                if child.style.bold: content = f"<b>{content}</b>"
                if child.style.italic: content = f"<i>{content}</i>"
                if child.style.underline: content = f"<u>{content}</u>"
                if child.style.code: content = f"<font face='Courier'>{content}</font>"
                text += content
            elif isinstance(child, Link):
                content = self._render_inline(child)
                text += f'<link href="{child.url}">{content}</link>'
            elif isinstance(child, Image):
                text += "[Image]"
        return text
