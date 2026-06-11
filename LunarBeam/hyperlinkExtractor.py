import re
import fitz
import json
import shutil
from pathlib import Path

def extract_media_and_links(config):
    zoom = config.render_zoom
    page_rect = config.page_rect

    doc = fitz.open(config.pdf_path)

    # --- Build named destination -> page number map ---
    named_dest_map = {}
    for item in doc.resolve_names():
        # item is a dict with keys 'name' (str) and 'page' (0-based int)
        if type(item) == dict and 'name' in item and 'page' in item:
            named_dest_map[item['name']] = int(item['page']) + 1   # 1‑based

    slide_metadata = {}
    for phys in range(1, config.num_pages + 1):
        page = doc[phys - 1]
        links = extract_links_for_page(page, zoom, page_rect, named_dest_map)
        slide_metadata[phys] = {"links": links, "media": []}
    doc.close()

    # Overlay media sidecar
    media_by_page = load_media_sidecar(config)

    for phys, media_list in media_by_page.items():
        if phys in slide_metadata:
            slide_metadata[phys]["media"].extend(media_list)
        else:
            slide_metadata[phys] = {"links": [], "media": media_list}

    # Copy media files
    media_out = config.output_dir / "media"
    media_out.mkdir(exist_ok=True)
    all_media_files = set()
    for page_data in slide_metadata.values():
        for m in page_data["media"]:
            all_media_files.add(m["file"])
    for fname in all_media_files:
        src = config.pdf_path.parent / fname
        if src.exists():
            shutil.copy(src, media_out / src.name)
        else:
            print(f"Warning: media file not found: {src}")
    # print(slide_metadata)
    return slide_metadata

NAV_PATTERNS = re.compile(
    r'^(Navigation\d+|page\.\d+|Doc-Start)$'
)
REMOVE_NAV_LINKS = True

def extract_links_for_page(page, zoom, page_rect, named_dest_map):
    links = page.get_links()
    link_data = []
    for link in links:
        rect = link["from"]
        x0 = round((rect.x0 - page_rect.x0) * zoom)
        x1 = round((rect.x1 - page_rect.x0) * zoom)
        y0 = round((page_rect.y1 - rect.y1) * zoom)
        y1 = round((page_rect.y1 - rect.y0) * zoom)
        w = x1 - x0
        h = y1 - y0
        if w <= 0 or h <= 0:
            continue

        kind = link["kind"]
        target_page = None
        url = None

        if kind == fitz.LINK_URI:
            url = link["uri"]

        elif kind in (fitz.LINK_GOTO, fitz.LINK_NAMED):
            # First, try direct page number (valid >=0)
            if "page" in link and link["page"] >= 0:
                target_page = link["page"] + 1
            else:
                # Try different keys for the named destination
                name = None
                for key in ("nameddest", "name", "named"):
                    if key in link:
                        name = link[key]
                        break
                if name and name in named_dest_map:
                    if NAV_PATTERNS.match(name) and REMOVE_NAV_LINKS:
                        continue
                    target_page = named_dest_map[name]

        if url:
            link_data.append({
                "type": "url",
                "url": url,
                "x": x0, "y": y0, "w": w, "h": h

            })
            print(url,x0, y0, w, h)
        elif target_page is not None:
            link_data.append({
                "type": "page",
                "target_page": target_page,
                "x": x0, "y": y0, "w": w, "h": h
            })
    return link_data

def load_media_sidecar(config):
    candidate = config.pdf_path.parent / (config.pdf_path.stem + "_media.json")
    if not candidate.exists():
        return {}  # no media sidecar

    with open(candidate, 'r', encoding='utf-8') as f:
        data = json.load(f)
    media_by_page = {}
    for item in data.get("media", []):
        phys = item["phys_page"]
        media_by_page.setdefault(phys, []).append({
            "type": item["type"],
            "file": item["file"],
            "x": item["x"], "y": item["y"],
            "w": item["w"], "h": item["h"],
            "autoplay": item.get("autoplay", False),
            "loop": item.get("loop", False),
            "muted": item.get("muted", False)
        })
    return media_by_page