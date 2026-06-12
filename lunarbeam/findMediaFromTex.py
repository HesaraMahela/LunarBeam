import re
import fitz
def extract_media_from_tex(config):
    """Scan .tex for \movie commands and build media dict with coordinates from PDF."""
    if not config.tex_path:
        return {}

    tex_content = config.tex_path.read_text(encoding='utf-8', errors='ignore')
    # Remove comments
    tex_content = re.sub(r'(?<!\\)%.*$', '', tex_content, flags=re.MULTILINE)

    # Find all \movie, \includemovie commands
    pattern = r'\\(?:movie|includemovie|sound)\s*(\[.*?\])?\s*\{([^}]*)\}\s*\{([^}]*)\}'
    commands = re.findall(pattern, tex_content)

    doc = fitz.open(config.pdf_path)
    zoom = config.render_zoom
    page_rect = config.page_rect

    media_by_page = {}

    for options, poster, filename in commands:
        # Basic option parsing
        autoplay = 'autostart' in options or 'autoplay' in options
        loop = 'loop' in options or 'repeat' in options
        muted = 'muted' in options or 'volume=0' in options  # simplistic

        # Remove any LaTeX formatting from poster (e.g., \textbf{text})
        poster_text = re.sub(r'\\[a-zA-Z]+\{([^}]*)\}', r'\1', poster).strip()
        if not poster_text:
            continue

        # Search for poster_text in every physical page
        for phys in range(1, config.num_pages + 1):
            page = doc[phys - 1]
            found = page.search_for(poster_text)
            if found:
                # Use first match rectangle (assume only one)
                rect = found[0]
                x0 = round((rect.x0 - page_rect.x0) * zoom)
                x1 = round((rect.x1 - page_rect.x0) * zoom)
                y0 = round((page_rect.y1 - rect.y1) * zoom)
                y1 = round((page_rect.y1 - rect.y0) * zoom)
                w = x1 - x0
                h = y1 - y0
                if w > 0 and h > 0:
                    media_by_page.setdefault(phys, []).append({
                        "type": "video",   # todo: assume video for now; could be sound
                        "file": filename.strip(),
                        "x": x0, "y": y0, "w": w, "h": h,
                        "autoplay": autoplay,
                        "loop": loop,
                        "muted": muted
                    })
                break  # Assume command only appears on one page (or first match)

    doc.close()
    return media_by_page