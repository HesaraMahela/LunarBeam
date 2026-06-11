import re

def extract_notes_from_tex(tex_path):
    with open(tex_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Remove comments (naive but effective: strip lines starting with %)
    # Better: only remove line comments, not mid-line % as those could be valid.
    # We'll use a simple approach: remove everything from % to end of line.
    content = re.sub(r'(?<!\\)%.*$', '', content, flags=re.MULTILINE)

    notes_by_frame = []   # index = frame index (0-based)
    current_frame = -1

    # Find \begin{frame}...\end{frame} blocks
    # We'll iterate over matches of \begin{frame} and \note{
    pos = 0
    while pos < len(content):
        # Look for next interesting token
        frame_match = re.search(r'\\begin\{frame\}', content[pos:])
        note_match = re.search(r'\\note\s*\{', content[pos:])

        # Determine which token comes first (or neither)
        frame_pos = frame_match.start() + pos if frame_match else float('inf')
        note_pos = note_match.start() + pos if note_match else float('inf')

        if frame_pos == float('inf') and note_pos == float('inf'):
            break

        if frame_pos < note_pos:
            # Start of a new frame
            current_frame += 1
            pos = frame_match.end() + pos
        else:
            # Found a \note command
            # The note_match group(0) starts with \note{, we need to extract content
            # note_match.end() gives the position after '{'
            brace_pos = note_match.end() + pos - 1  # index of '{'
            note_text, new_pos = extract_balanced_braces(content, brace_pos)
            if note_text is not None:
                # Ensure notes_by_frame has enough entries
                while len(notes_by_frame) <= current_frame:
                    notes_by_frame.append("")
                notes_by_frame[current_frame] = note_text.strip()
                pos = new_pos
            else:
                # Unbalanced braces, skip
                pos = brace_pos + 1
    return notes_by_frame


def extract_balanced_braces(text, start):
    """
    Given text and the index of the opening brace '{', return the substring
    from start+1 to the matching closing brace, and the index after '}'.
    Returns (content, new_pos) or (None, -1) if unbalanced.
    """
    assert text[start] == '{'
    depth = 1
    i = start + 1
    while i < len(text) and depth > 0:
        if text[i] == '{':
            depth += 1
        elif text[i] == '}':
            depth -= 1
        i += 1
    if depth == 0:
        return text[start+1:i-1], i
    return None, -1

def assign_notes_to_slides(logical_slides, notes_list):
    for i, slide in enumerate(logical_slides):
        slide.notes = notes_list[i] if i < len(notes_list) else ""


def extract_notes(config):
    """
    Parse the TeX source and attach notes to each LogicalSlide in config.logical_slides.
    """
    if config.tex_path is None:
        for slide in config.logical_slides:
            slide.notes = ""
        print("No TeX source found – skipping notes extraction.")
        return

    print("Extracting notes from TeX source...")
    notes_list = extract_notes_from_tex(config.tex_path)
    assign_notes_to_slides(config.logical_slides, notes_list)
    print(f"Extracted notes for {len(notes_list)} frames.")