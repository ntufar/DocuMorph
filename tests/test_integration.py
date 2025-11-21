import pytest
from pathlib import Path
from documorph import Converter

@pytest.fixture
def converter():
    return Converter()

def test_markdown_to_html(converter, tmp_path):
    source = tmp_path / "test.md"
    source.write_text("# Hello\n\nThis is a **test**.", encoding="utf-8")
    
    target = tmp_path / "output.html"
    
    converter.convert(source, target)
    
    assert target.exists()
    content = target.read_text(encoding="utf-8")
    assert "<h1>Hello</h1>" in content
    assert "<strong>test</strong>" in content

def test_html_to_markdown(converter, tmp_path):
    source = tmp_path / "test.html"
    source.write_text("<h1>Hello</h1><p>This is a <strong>test</strong>.</p>", encoding="utf-8")
    
    target = tmp_path / "output.md"
    
    converter.convert(source, target)
    
    assert target.exists()
    content = target.read_text(encoding="utf-8")
    assert "# Hello" in content
    assert "**test**" in content
