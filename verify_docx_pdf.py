from documorph import Converter
from pathlib import Path

def verify_conversions():
    converter = Converter()
    
    # Create a dummy markdown file
    md_content = """# Test Document

This is a **test** document with a list:
- Item 1
- Item 2

And a table:

| Header 1 | Header 2 |
|----------|----------|
| Cell 1   | Cell 2   |
"""
    Path("test_input.md").write_text(md_content, encoding="utf-8")
    
    print("Converting Markdown to DOCX...")
    try:
        converter.convert("test_input.md", "test_output.docx")
        print("Success: test_output.docx created.")
    except ImportError as e:
        print(f"Skipped DOCX: {e}")
    except Exception as e:
        print(f"Error DOCX: {e}")

    print("\nConverting Markdown to PDF...")
    try:
        converter.convert("test_input.md", "test_output.pdf")
        print("Success: test_output.pdf created.")
    except ImportError as e:
        print(f"Skipped PDF: {e}")
    except Exception as e:
        print(f"Error PDF: {e}")

if __name__ == "__main__":
    verify_conversions()
