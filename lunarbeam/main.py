#LunarBeam/main.py
from lunarbeam.cli import parse_args
from lunarbeam.htmlGenerator import generate_html
from lunarbeam.hyperlinkExtractor import extract_media_and_links
from lunarbeam.logicalPage import reconstruct_overlays
from lunarbeam.noteTaker import extract_notes
from lunarbeam.projectConfig import phase1_discovery
from lunarbeam.render import render_slides


def main():
    args = parse_args()
    config = phase1_discovery(args)
    print(f"PDF: {config.pdf_path} ({config.num_pages} pages)")
    if config.tex_path:
        print(f"TeX source: {config.tex_path}")
    if config.nav_path:
        print(f"Nav file: {config.nav_path} ({len(config.nav_entries)} entries)")

    else:
        print("No .nav file found – will not use overlay grouping.")
    print(f"Output: {config.output_dir}")
    print(f"number of pages: {config.num_pages}")

    render_slides(config)  # <-- Phase 2
    config.logical_slides = reconstruct_overlays(config)
    print(f"Reconstructed {len(config.logical_slides)} logical slides.")

    config.slide_metadata = extract_media_and_links(config)
    print(f"Extracted metadata for {len(config.slide_metadata)} pages.")

    #extract_notes(config)
    # Debug: check a page that should have an internal link
    print("Metadata for page 12:", config.slide_metadata)

    generate_html(config)  # <-- Phase 6
    print("Presentation built successfully!")


if __name__ == "__main__":
    main()