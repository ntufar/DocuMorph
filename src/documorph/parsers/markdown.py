from typing import Union, IO, List, Dict, Any
from pathlib import Path
from markdown_it import MarkdownIt
from markdown_it.token import Token
from ..ir.elements import (
    Document, Section, Paragraph, Heading, ListElement, ListItem,
    BlockQuote, CodeBlock, ThematicBreak, Text, Link, Image, Element
)
from ..ir.styles import TextStyle
from .base import BaseParser

class MarkdownParser(BaseParser):
    def __init__(self):
        self.md = MarkdownIt("commonmark", {"breaks": True, "html": True})

    def parse(self, input_data: Union[str, Path, IO]) -> Document:
        content = ""
        if isinstance(input_data, (str, Path)) and Path(str(input_data)).exists():
            with open(input_data, "r", encoding="utf-8") as f:
                content = f.read()
        elif hasattr(input_data, "read"):
            content = input_data.read()
        else:
            content = str(input_data)

        tokens = self.md.parse(content)
        return self._tokens_to_ir(tokens)

    def _tokens_to_ir(self, tokens: List[Token]) -> Document:
        doc = Document()
        current_parent: Element = doc
        stack: List[Element] = [doc]

        i = 0
        while i < len(tokens):
            token = tokens[i]
            
            if token.type == "heading_open":
                level = int(token.tag[1])
                heading = Heading(level=level)
                current_parent.children.append(heading)
                stack.append(heading)
                current_parent = heading
            elif token.type == "heading_close":
                stack.pop()
                current_parent = stack[-1]
            
            elif token.type == "paragraph_open":
                p = Paragraph()
                current_parent.children.append(p)
                stack.append(p)
                current_parent = p
            elif token.type == "paragraph_close":
                stack.pop()
                current_parent = stack[-1]
            
            elif token.type == "bullet_list_open":
                l = ListElement(ordered=False)
                current_parent.children.append(l)
                stack.append(l)
                current_parent = l
            elif token.type == "bullet_list_close":
                stack.pop()
                current_parent = stack[-1]
            
            elif token.type == "ordered_list_open":
                start = token.attrs.get("start", 1)
                l = ListElement(ordered=True, start=int(start))
                current_parent.children.append(l)
                stack.append(l)
                current_parent = l
            elif token.type == "ordered_list_close":
                stack.pop()
                current_parent = stack[-1]
            
            elif token.type == "list_item_open":
                li = ListItem()
                current_parent.children.append(li)
                stack.append(li)
                current_parent = li
            elif token.type == "list_item_close":
                stack.pop()
                current_parent = stack[-1]
            
            elif token.type == "blockquote_open":
                bq = BlockQuote()
                current_parent.children.append(bq)
                stack.append(bq)
                current_parent = bq
            elif token.type == "blockquote_close":
                stack.pop()
                current_parent = stack[-1]
            
            elif token.type == "fence" or token.type == "code_block":
                code = CodeBlock(content=token.content, language=token.info)
                current_parent.children.append(code)
            
            elif token.type == "hr":
                current_parent.children.append(ThematicBreak())
            
            elif token.type == "inline":
                self._process_inline(token.children, current_parent)
            
            i += 1
        
        return doc

    def _process_inline(self, tokens: List[Token], parent: Element):
        if not tokens:
            return

        i = 0
        style_stack: List[TextStyle] = [TextStyle()]
        
        while i < len(tokens):
            token = tokens[i]
            
            if token.type == "text":
                # Merge current styles
                current_style = self._merge_styles(style_stack)
                parent.children.append(Text(content=token.content, style=current_style))
            
            elif token.type == "link_open":
                link = Link(url=token.attrs.get("href", ""), title=token.attrs.get("title"), content=[])
                parent.children.append(link)
                # Recursively process link content? 
                # For simplicity in this iteration, we'll treat link as a container and push it to a temporary stack if we were fully recursive,
                # but markdown-it flattens inline tokens.
                # Actually, markdown-it inline tokens are flat. link_open is followed by text/image/etc, then link_close.
                # We need to handle this hierarchy.
                
                # Let's use a sub-processor for the link content
                # Find the matching close token
                depth = 1
                j = i + 1
                link_tokens = []
                while j < len(tokens):
                    if tokens[j].type == "link_open":
                        depth += 1
                    elif tokens[j].type == "link_close":
                        depth -= 1
                        if depth == 0:
                            break
                    link_tokens.append(tokens[j])
                    j += 1
                
                self._process_inline(link_tokens, link)
                i = j # Skip processed tokens
            
            elif token.type == "image":
                img = Image(
                    src=token.attrs.get("src", ""),
                    alt=token.content,
                    title=token.attrs.get("title")
                )
                parent.children.append(img)
            
            elif token.type == "strong_open":
                style_stack.append(TextStyle(bold=True))
            elif token.type == "strong_close":
                style_stack.pop()
            
            elif token.type == "em_open":
                style_stack.append(TextStyle(italic=True))
            elif token.type == "em_close":
                style_stack.pop()
                
            elif token.type == "code_inline":
                current_style = self._merge_styles(style_stack)
                current_style.code = True
                parent.children.append(Text(content=token.content, style=current_style))
            
            elif token.type == "softbreak":
                parent.children.append(Text(content="\n"))
            
            elif token.type == "hardbreak":
                parent.children.append(Text(content="\n"))

            i += 1

    def _merge_styles(self, style_stack: List[TextStyle]) -> TextStyle:
        merged = TextStyle()
        for style in style_stack:
            if style.bold: merged.bold = True
            if style.italic: merged.italic = True
            if style.underline: merged.underline = True
            if style.strikethrough: merged.strikethrough = True
            if style.code: merged.code = True
            if style.color: merged.color = style.color
        return merged
