import re
import sys




def validate_nav(nav_path, pdf_page_count):
    if nav_path is None:
        return None  # no overlay info
    content = nav_path.read_text(encoding='utf-8', errors='ignore')
    # Each physical page gets one \beamer@slideinframe{<page>}{<overlay_index>}
    matches = re.findall(r'\\beamer@slideinframe\{(\d+)\}\{(\d+)\}', content)
    nav_pages = len(matches)
    if nav_pages != pdf_page_count:
        print(f"Warning: PDF has {pdf_page_count} pages, but .nav file references {nav_pages} pages.")
        # if not args.no_validate:
        #     sys.exit(1)  # or raise an exception
    #todo: Optionally store the mapping for later phases.

    return matches  # list of (page, overlay_index)