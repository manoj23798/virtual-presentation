"""
Convert README.md to a professionally formatted Word document (.docx)
"""

import re
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml

def setup_styles(doc):
    """Configure document styles for a professional look."""
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)
    font.color.rgb = RGBColor(0x33, 0x33, 0x33)
    style.paragraph_format.space_after = Pt(6)
    style.paragraph_format.line_spacing = 1.15

    for i in range(1, 4):
        heading = doc.styles[f'Heading {i}']
        heading.font.name = 'Calibri'
        heading.font.color.rgb = RGBColor(0x1a, 0x1a, 0x2e)
        heading.font.bold = True
        if i == 1:
            heading.font.size = Pt(22)
            heading.paragraph_format.space_before = Pt(24)
            heading.paragraph_format.space_after = Pt(12)
        elif i == 2:
            heading.font.size = Pt(16)
            heading.paragraph_format.space_before = Pt(18)
            heading.paragraph_format.space_after = Pt(8)
        else:
            heading.font.size = Pt(13)
            heading.paragraph_format.space_before = Pt(12)
            heading.paragraph_format.space_after = Pt(6)

def set_cell_shading(cell, color):
    """Set background color of a table cell."""
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)

def add_styled_table(doc, headers, rows):
    """Add a nicely formatted table."""
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'

    # Header row
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ''
        p = cell.paragraphs[0]
        run = p.add_run(header)
        run.bold = True
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.name = 'Calibri'
        set_cell_shading(cell, "1a1a2e")

    # Data rows
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = table.rows[r_idx + 1].cells[c_idx]
            cell.text = ''
            p = cell.paragraphs[0]
            # Bold the first column
            run = p.add_run(str(val))
            run.font.size = Pt(10)
            run.font.name = 'Calibri'
            if c_idx == 0:
                run.bold = True
            if r_idx % 2 == 0:
                set_cell_shading(cell, "f0f4ff")

    doc.add_paragraph()  # spacing

def add_code_block(doc, code_text):
    """Add a code block with monospace font and gray background."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.left_indent = Cm(1)
    run = p.add_run(code_text)
    run.font.name = 'Consolas'
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(0x2d, 0x2d, 0x2d)

def clean_md(text):
    """Remove markdown formatting artifacts."""
    text = re.sub(r'^\*\*(.+?)\*\*$', r'\1', text)
    text = text.replace('**', '').replace('`', '').replace('*', '')
    text = re.sub(r'\[(.+?)\]\(.+?\)', r'\1', text)  # remove links
    text = re.sub(r'<br>', '\n', text)
    return text.strip()

def parse_table(lines, start_idx):
    """Parse a markdown table starting at start_idx. Returns (headers, rows, end_idx)."""
    headers = [h.strip() for h in lines[start_idx].strip('|').split('|')]
    headers = [clean_md(h) for h in headers if h.strip()]
    
    rows = []
    i = start_idx + 2  # skip separator line
    while i < len(lines) and lines[i].strip().startswith('|'):
        cols = [c.strip() for c in lines[i].strip('|').split('|')]
        cols = [clean_md(c) for c in cols if c.strip() != '']
        if cols:
            rows.append(cols)
        i += 1
    return headers, rows, i

def convert_readme_to_docx():
    with open('README.md', 'r', encoding='utf-8') as f:
        content = f.read()

    lines = content.split('\n')

    doc = Document()

    # Page margins
    for section in doc.sections:
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.54)
        section.left_margin = Cm(2.54)
        section.right_margin = Cm(2.54)

    setup_styles(doc)

    # ---- TITLE PAGE ----
    doc.add_paragraph()
    doc.add_paragraph()
    doc.add_paragraph()

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run('AI Virtual Presentation System')
    run.bold = True
    run.font.size = Pt(28)
    run.font.color.rgb = RGBColor(0x1a, 0x1a, 0x2e)
    run.font.name = 'Calibri'

    doc.add_paragraph()

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run('A Touchless, AI-Powered Presentation Control System\nUsing Real-Time Hand Gesture Recognition')
    run.font.size = Pt(14)
    run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    run.font.name = 'Calibri'

    doc.add_paragraph()
    doc.add_paragraph()

    details = doc.add_paragraph()
    details.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = details.add_run('Project Documentation')
    run.font.size = Pt(14)
    run.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
    run.font.name = 'Calibri'
    run.bold = True

    doc.add_paragraph()

    tech = doc.add_paragraph()
    tech.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = tech.add_run('Technologies: React.js | Spring Boot 3 | MediaPipe | Docker | MySQL')
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    run.font.name = 'Calibri'

    doc.add_page_break()

    # ---- TABLE OF CONTENTS HEADER ----
    doc.add_heading('Table of Contents', level=1)
    toc_items = [
        '1. Abstract',
        '2. Software Specification',
        '3. Existing System Drawbacks',
        '4. Proposed Methodology',
        '5. Literature Review',
        '6. System Architecture Diagram',
        '7. Module Description',
        '8. Project Overview',
        '9. Architecture',
        '10. Technology Stack',
        '11. Project Structure',
        '12. Backend Deep Dive',
        '13. Frontend Deep Dive',
        '14. Docker Setup',
        '15. API Endpoints',
        '16. How to Run',
        '17. User Flow',
        '18. Hand Gesture Guide',
        '19. Key Features',
    ]
    for item in toc_items:
        p = doc.add_paragraph(item)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.left_indent = Cm(1)

    doc.add_page_break()

    # ---- PROCESS MARKDOWN ----
    i = 0
    in_code_block = False
    code_lines = []
    skip_toc = False

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Skip the first title line (already on title page)
        if stripped.startswith('# ') and 'AI Virtual Presentation System' in stripped:
            i += 1
            continue

        # Skip the subtitle/quote
        if stripped.startswith('>') and 'futuristic' in stripped.lower():
            i += 1
            continue

        # Skip horizontal rules
        if stripped == '---':
            i += 1
            continue

        # Skip the TOC section (we already made one)
        if stripped == '## 📋 Table of Contents':
            skip_toc = True
            i += 1
            continue

        if skip_toc:
            if stripped.startswith('## ') and 'Table of Contents' not in stripped:
                skip_toc = False
            elif stripped.startswith('- ['):
                i += 1
                continue
            elif stripped == '':
                i += 1
                continue
            else:
                skip_toc = False

        # Code blocks
        if stripped.startswith('```'):
            if in_code_block:
                # End code block
                add_code_block(doc, '\n'.join(code_lines))
                code_lines = []
                in_code_block = False
            else:
                in_code_block = True
                code_lines = []
            i += 1
            continue

        if in_code_block:
            code_lines.append(line)
            i += 1
            continue

        # Tables
        if '|' in stripped and i + 1 < len(lines) and re.match(r'\|[\s\-:|]+\|', lines[i + 1].strip()):
            headers, rows, end_idx = parse_table(lines, i)
            if headers and rows:
                add_styled_table(doc, headers, rows)
            i = end_idx
            continue

        # Headings
        if stripped.startswith('## '):
            heading_text = re.sub(r'[^\w\s().,:/\-–—&+\'\"]+', '', stripped[3:]).strip()
            doc.add_heading(heading_text, level=1)
            i += 1
            continue

        if stripped.startswith('### '):
            heading_text = re.sub(r'[^\w\s().,:/\-–—&+\'\"]+', '', stripped[4:]).strip()
            doc.add_heading(heading_text, level=2)
            i += 1
            continue

        # Blockquotes / Notes
        if stripped.startswith('> **Note:**') or stripped.startswith('> '):
            text = re.sub(r'^>\s*', '', stripped)
            text = clean_md(text)
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(1)
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(4)
            run = p.add_run(text)
            run.italic = True
            run.font.size = Pt(10)
            run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
            i += 1
            continue

        # Numbered lists
        num_match = re.match(r'^(\d+)\.\s+(.+)', stripped)
        if num_match:
            text = clean_md(num_match.group(2))
            p = doc.add_paragraph(style='List Number')
            # Handle bold portions
            parts = re.split(r'\*\*(.+?)\*\*', num_match.group(2))
            p.text = ''
            for idx, part in enumerate(parts):
                part_clean = clean_md(part)
                if not part_clean:
                    continue
                run = p.add_run(part_clean)
                run.font.size = Pt(11)
                run.font.name = 'Calibri'
            i += 1
            continue

        # Bullet lists
        if stripped.startswith('- ') or stripped.startswith('* '):
            text = clean_md(stripped[2:])
            p = doc.add_paragraph(text, style='List Bullet')
            p.runs[0].font.size = Pt(11) if p.runs else None
            i += 1
            continue

        # Empty lines
        if stripped == '':
            i += 1
            continue

        # Regular paragraphs
        text = clean_md(stripped)
        if text:
            p = doc.add_paragraph()
            # Try to preserve some bold formatting
            raw = stripped
            segments = re.split(r'(\*\*.+?\*\*)', raw)
            for seg in segments:
                seg_clean = clean_md(seg)
                if not seg_clean:
                    continue
                run = p.add_run(seg_clean)
                run.font.size = Pt(11)
                run.font.name = 'Calibri'
                if seg.startswith('**') and seg.endswith('**'):
                    run.bold = True

        i += 1

    # ---- SAVE ----
    output_path = 'AI_Virtual_Presentation_System_Documentation.docx'
    doc.save(output_path)
    print(f"Document saved: {output_path}")

if __name__ == '__main__':
    convert_readme_to_docx()
