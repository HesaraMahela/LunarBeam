import json
from pathlib import Path
from jinja2 import Environment, FileSystemLoader

def generate_html(config):
    template_dir = Path(__file__).parent / "templates"
    env = Environment(loader=FileSystemLoader(str(template_dir)))
    template = env.get_template("index.html.j2")

    img_w = config.slide_width if not config.resolution_override else config.render_resolution[0]
    img_h = config.slide_height if not config.resolution_override else config.render_resolution[1]

    page_width = config.slide_width
    page_height = config.slide_height

    all_steps = []
    page_to_slide_index = {}

    for log_slide in config.logical_slides:
        for step in log_slide.steps:
            phys = step.physical_page
            meta = config.slide_metadata.get(phys, {"links": [], "media": []})

            # Convert links to percentages
            links_pct = []
            for link in meta["links"]:
                links_pct.append({
                    "type": link["type"],
                    "url": link.get("url", ""),
                    "target_page": link.get("target_page"),
                    "x": round(link["x"] / page_width * 100, 4),
                    "y": round(100-((link["y"]+link["h"]) / page_height * 100), 4),
                    "w": round(link["w"] / page_width * 100, 4),
                    "h": round(link["h"] / page_height * 100, 4)
                })

            # Convert media to percentages
            media_pct = []
            for med in meta["media"]:
                media_pct.append({
                    "type": med["type"],
                    "src": med["file"],
                    "x": round(med["x"] / page_width * 100, 4),
                    "y": round(med["y"] / page_height * 100, 4),
                    "w": round(med["w"] / page_width * 100, 4),
                    "h": round(med["h"] / page_height * 100, 4),
                    "autoplay": str(med.get("autoplay", False)).lower(),
                    "loop": str(med.get("loop", False)).lower(),
                    "muted": str(med.get("muted", False)).lower()
                })

            step_data = {
                "image": step.image_file,
                "links": links_pct,
                "media": media_pct,
                "notes": log_slide.notes or ""
            }
            idx = len(all_steps)
            all_steps.append(step_data)
            page_to_slide_index[phys] = idx

    # Render
    html = template.render(
        title=config.pdf_path.stem.replace('_', ' ').title(),
        image_width=img_w,
        image_height=img_h,
        slide_width=config.slide_width,
        all_steps_json=json.dumps(all_steps),
        page_to_slide_index_json=json.dumps(page_to_slide_index)
    )

    index_path = config.output_dir / "index.html"
    index_path.write_text(html, encoding='utf-8')
    print(f"Generated {index_path}")