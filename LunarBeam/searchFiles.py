from pathlib import Path


def discover_files(pdf_path: Path, tex_override=None, nav_override=None, project_dir=None):
    pdf_path = pdf_path.resolve()
    search_dir = project_dir.resolve() if project_dir else pdf_path.parent
    base = pdf_path.stem

    tex_file = tex_override
    nav_file = nav_override

    if tex_file is None:
        candidate = search_dir / f"{base}.tex"
        tex_file = candidate if candidate.exists() else None
    else:
        tex_file = tex_file.resolve()
        if not tex_file.exists():
            raise FileNotFoundError(f"TeX file not found: {tex_file}")

    if nav_file is None:
        candidate = search_dir / f"{base}.nav"
        nav_file = candidate if candidate.exists() else None
    else:
        nav_file = nav_file.resolve()
        if not nav_file.exists():
            raise FileNotFoundError(f"Nav file not found: {nav_file}")

    return pdf_path, tex_file, nav_file