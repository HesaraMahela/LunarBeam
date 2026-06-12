from dataclasses import dataclass
from pathlib import Path
from typing import Optional, List, Tuple

from lunarbeam.navReader import validate_nav
from lunarbeam.pdfUtil import validate_pdf
from lunarbeam.searchFiles import discover_files


@dataclass
class ProjectConfig:
    pdf_path: Path
    tex_path: Optional[Path]
    nav_path: Optional[Path]
    output_dir: Path
    num_pages: int
    nav_entries: Optional[List[Tuple[int, int]]] # from .nav
    render_resolution: Optional[Tuple[int, int]]
    resolution_override: bool = False



def phase1_discovery(args):
    pdf_path = args.pdf.resolve()
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    pdf_path, tex_path, nav_path = discover_files(
        pdf_path,
        tex_override=args.tex,
        nav_override=args.nav,
        project_dir=args.project_dir
    )

    num_pages = validate_pdf(pdf_path)

    nav_entries = None
    if nav_path:
        nav_entries = validate_nav(nav_path, num_pages)

    output_dir = args.output if args.output else pdf_path.parent / (pdf_path.stem + "_pres")
    output_dir.mkdir(parents=True, exist_ok=True)


    # if --resolution is given, we can add it to config here, or pass it through kwargs to render_slides()

    if args.resolution is not None:
        print(f"Using custom resolution: {args.resolution}")
        render_resolution = args.resolution
        resolution_override = True
    else:
        print("Using default resolution (max 1920x1080)")
        render_resolution = (1920, 1080)  # or derive from PDF/document later
        resolution_override = False

    return ProjectConfig(
        pdf_path=pdf_path,
        tex_path=tex_path,
        nav_path=nav_path,
        output_dir=output_dir,
        num_pages=num_pages,
        nav_entries=nav_entries,
    render_resolution=render_resolution,
    resolution_override=resolution_override
    )