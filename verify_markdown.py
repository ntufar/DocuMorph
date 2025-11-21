from documorph.parsers.markdown import MarkdownParser
from documorph.writers.markdown import MarkdownWriter
from documorph.ir.elements import Document

def test_markdown():
    parser = MarkdownParser()
    writer = MarkdownWriter()
    
    md_content = "# Hello\n\nThis is a **bold** test."
    doc = parser.parse(md_content)
    
    print("IR Structure:")
    print(doc)
    
    output = writer._render_element(doc)
    print("\nGenerated Markdown:")
    print(output)

if __name__ == "__main__":
    test_markdown()
