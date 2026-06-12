import sys

import fitz
from pathlib import Path
from tqdm import tqdm   # for progress bar, optional

def render_slides(config,*args,**kwargs):
    pdf_path = config.pdf_path
    slides_dir = config.output_dir / "slides"
    thumbs_dir = config.output_dir / "thumbs"
    slides_dir.mkdir(parents=True, exist_ok=True)
    thumbs_dir.mkdir(parents=True, exist_ok=True)

    doc = fitz.open(pdf_path)
    num_pages = len(doc)


    # Use first page to determine zoom level (assume all pages same size)
    if num_pages <1:
        print("Error: PDF has no pages.")
        sys.exit()
    page0 = doc[0]

    # zoom = get_render_zoom(page0, **kwargs)
    zoom = get_render_zoom(page0, max_width=config.render_resolution[0], max_height=config.render_resolution[1])
    config.render_zoom = zoom
    config.page_rect = page0.rect  # PDF points, bottom-left origin
    thumb_zoom = 256 / page0.rect.width

    print(f"Rendering {num_pages} slides at zoom {zoom:.2f} (approx {int(page0.rect.width*zoom)}x{int(page0.rect.height*zoom)})")

    for page_num in tqdm(range(num_pages), desc="Rendering slides"):
        page = doc[page_num]
        # Full slide
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom))
        # config.slide_width = pix.width
        # config.slide_height = pix.height
        slide_name = f"slide_{page_num+1:03d}.png"
        pix.save(slides_dir / slide_name)

        # Thumbnail
        thumb_pix = page.get_pixmap(matrix=fitz.Matrix(thumb_zoom, thumb_zoom))
        thumb_name = f"thumb_{page_num+1:03d}.jpg"
        # Save as JPEG with quality
        thumb_pix.save(thumbs_dir / thumb_name, jpg_quality=80)

    doc.close()

    print("Slide rendering complete.")



def get_render_zoom(page, max_width=1920, max_height=1080):
    rect = page.rect
    zoom_w = max_width / rect.width
    zoom_h = max_height / rect.height
    return min(zoom_w, zoom_h)