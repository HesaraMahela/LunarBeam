

def flattenSlides(config):
    slides_for_template = []
    for log_slide in config.logical_slides:
        vertical_steps = []
        for step in log_slide.steps:
            phys = step.physical_page
            meta = config.slide_metadata.get(phys, {"links": [], "media": []})
            page_to_slide = {}  # physical page -> (h, v)
            for h_idx, log_slide in enumerate(config.logical_slides):
                for v_idx, step in enumerate(log_slide.steps):
                    page_to_slide[step.physical_page] = {"h": h_idx, "v": v_idx}
            vertical_steps.append({
                "image": step.image_file,
                "links": meta["links"],
                "media": meta["media"]
            })
        slides_for_template.append({
            "frame": log_slide.frame_number,
            "steps": vertical_steps,
            "notes": log_slide.notes
        })