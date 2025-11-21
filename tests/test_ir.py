from documorph.ir.elements import Document, Paragraph, Text, Heading
from documorph.ir.styles import TextStyle

def test_document_creation():
    doc = Document()
    assert doc.children == []

def test_paragraph_nesting():
    p = Paragraph()
    t = Text(content="Hello")
    p.children.append(t)
    assert len(p.children) == 1
    assert p.children[0].content == "Hello"

def test_text_style():
    style = TextStyle(bold=True, color="red")
    t = Text(content="Styled", style=style)
    assert t.style.bold is True
    assert t.style.color == "red"
