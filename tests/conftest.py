# tests/conftest.py
import json

import fitz  # PyMuPDF
import pytest
import tempfile
import shutil
from pathlib import Path

# ------------------------------------------------------------------
# Fixture that builds a synthetic Beamer project on the fly
# ------------------------------------------------------------------
@pytest.fixture
def sample_project(tmp_path):
    """
    Creates a temporary directory with:
        test.pdf
        test.nav
        test.tex
        test_media.json
        media/sample.mp4
        media/animation.gif
    Returns the path to the PDF.
    """
    project_dir = tmp_path / "project"
    project_dir.mkdir()
    media_dir = project_dir / "media"
    media_dir.mkdir()

    pdf_path = project_dir / "test.pdf"
    nav_path = project_dir / "test.nav"
    tex_path = project_dir / "test.tex"
    json_path = project_dir / "test_media.json"

    # ---------- 1. Build a 2-page PDF with links and text ----------
    doc = fitz.open()
    # Page 1: some text and an external link
    page1 = doc.new_page(width=453.5, height=255.1)  # 16:9 Beamer size in points
    page1.insert_text((50, 50), "First page – external link", fontsize=20)
    link_rect = fitz.Rect(50, 70, 250, 90)
    page1.insert_link({"kind": fitz.LINK_URI, "uri": "https://example.com", "from": link_rect})
    page1.insert_text(link_rect.tl, "Click me", fontsize=14)  # visible text

    # Page 2: internal link target and a movie poster text
    page2 = doc.new_page(width=453.5, height=255.1)
    page2.insert_text((50, 50), "Second page – video placeholder", fontsize=20)
    # The poster text that extract_media_from_tex will search for
    poster_text = "Movie poster text for frame 2"
    page2.insert_text((50, 100), poster_text, fontsize=16)
    # Named destination for internal link
    page2.insert_text((50, 150), "Target of internal link", fontsize=14)
    # (We don't create a named destination explicitly; later we'll add a goto link from page1)
    doc.save(pdf_path)
    doc.close()

    # ---------- 2. Create a .nav file (2 physical pages → 2 overlays of frame 1) ----------
    nav_content = r"""
\beamer@endmode
\beamer@slideinframe{1}{0}
\beamer@framepages{1}{1}
\beamer@slideinframe{2}{1}
\beamer@framepages{2}{1}
"""
    nav_path.write_text(nav_content.strip(), encoding="utf-8")

    # ---------- 3. Create a .tex file with notes and a movie command ----------
    tex_content = r"""
\documentclass[aspectratio=169]{beamer}
\begin{document}
\begin{frame}{First Frame}
    \item First bullet \pause
    \note{This is a note for frame 1}
\end{frame}
\begin{frame}{Second Frame}
    \movie[autostart,loop]{Movie poster text for frame 2}{media/sample.mp4}
    \note{Note for second frame}
\end{frame}
\end{document}
"""
    tex_path.write_text(tex_content.strip(), encoding="utf-8")

    # ---------- 4. Create a media sidecar (optional, coexists) ----------
    # We'll also include a manual GIF overlay for testing manual JSON
    json_data = {
        "media": [
            {
                "phys_page": 2,
                "type": "gif",
                "file": "media/animation.gif",
                "x": 50,
                "y": 150,
                "w": 200,
                "h": 100,
                "autoplay": True,
                "loop": True,
                "muted": False
            }
        ]
    }
    json_path.write_text(json.dumps(json_data), encoding="utf-8")

    # ---------- 5. Create dummy media files ----------
    (media_dir / "sample.mp4").write_text("dummy video content", encoding="utf-8")
    (media_dir / "animation.gif").write_text("dummy gif content", encoding="utf-8")

    return pdf_path   # the test functions will use this as the CLI argument