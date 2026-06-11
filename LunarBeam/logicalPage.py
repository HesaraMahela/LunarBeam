import re
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class OverlayStep:
    physical_page: int
    image_file: str
    overlay_index: int

@dataclass
class LogicalSlide:
    frame_number: int
    steps: List[OverlayStep] = field(default_factory=list)
    notes: str = ""

def reconstruct_overlays(config):
    if config.nav_path is None:
        # No .nav file – each physical page becomes its own logical slide
        logical_slides = []
        for page_num in range(1, config.num_pages + 1):
            step = OverlayStep(
                physical_page=page_num,
                image_file=f"slides/slide_{page_num:03d}.png",
                overlay_index=0
            )
            logical_slides.append(LogicalSlide(frame_number=page_num, steps=[step]))
        return logical_slides

    # Parse .nav file
    content = config.nav_path.read_text(encoding='utf-8', errors='ignore')

    frame_map = {}
    for match in re.finditer(r'\\beamer@framepages\{(\d+)\}\{(\d+)\}', content):
        phys = int(match.group(1))
        frame = int(match.group(2))
        frame_map[phys] = frame

    overlay_map = {}
    for match in re.finditer(r'\\beamer@slideinframe\{(\d+)\}\{(\d+)\}', content):
        phys = int(match.group(1))
        overlay = int(match.group(2))
        overlay_map[phys] = overlay

    # Build entries for each physical page
    entries = []
    for phys_page in range(1, config.num_pages + 1):
        frame = frame_map.get(phys_page)
        overlay = overlay_map.get(phys_page, 0)
        if frame is None:
            # Fallback: treat as own frame
            frame = phys_page
        entries.append((frame, overlay, phys_page))

    # Sort and group by frame
    entries.sort(key=lambda x: (x[0], x[1]))  # sort by frame, then overlay
    logical_slides = []
    current_frame = None
    current_steps = []
    for frame, overlay, phys in entries:
        if frame != current_frame:
            if current_steps:
                logical_slides.append(LogicalSlide(frame_number=current_frame, steps=current_steps))
            current_frame = frame
            current_steps = []
        current_steps.append(OverlayStep(
            physical_page=phys,
            image_file=f"slides/slide_{phys:03d}.png",
            overlay_index=overlay
        ))
    if current_steps:
        logical_slides.append(LogicalSlide(frame_number=current_frame, steps=current_steps))

    return logical_slides