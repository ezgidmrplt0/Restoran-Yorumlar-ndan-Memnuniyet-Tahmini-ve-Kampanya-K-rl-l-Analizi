# -*- coding: utf-8 -*-
import os
import re
import sys
from fpdf import FPDF
from PIL import Image


class YBSReportPDF(FPDF):
    def header(self):
        if self.page_no() <= 1:
            # Page 1 has its own compact title block instead (see draw_compact_header)
            return
        self.set_font('Arial', '', 8)
        self.set_text_color(100, 116, 139)  # slate gray
        self.cell(0, 8, 'Restoran Yorumlarından Memnuniyet Tahmini ve Kampanya Kârlılığı Analizi', 0, 0, 'L')
        self.cell(0, 8, 'Yönetici Özeti Raporu', 0, 0, 'R')
        self.ln(8)
        self.set_draw_color(226, 232, 240)
        self.set_line_width(0.5)
        self.line(20, self.get_y(), 190, self.get_y())
        self.ln(4)

    def footer(self):
        self.set_y(-13)
        self.set_font('Arial', '', 8)
        self.set_text_color(100, 116, 139)
        self.cell(0, 8, f'Sayfa {self.page_no()}', 0, 0, 'C')


def clean_markdown_formatting(text):
    text = text.replace('**', '')
    text = text.replace('`', '')
    # LaTeX-ish leftovers
    text = text.replace('$$', '')
    text = text.replace('$', '')
    text = text.replace('\\ge', '>=')
    text = text.replace('\\le', '<=')
    text = text.replace('\\times', 'x')
    text = text.replace('\\begin{cases}', '')
    text = text.replace('\\end{cases}', '')
    text = text.replace('\\text', '')
    text = text.replace('\\{', '')
    text = text.replace('\\}', '')
    text = text.replace('{', '')
    text = text.replace('}', '')
    # Stray backslashes left over from any other LaTeX command
    text = re.sub(r'\\(?![a-zA-Z])', '', text)
    # Single-asterisk italics markers (we don't render italics separately, just drop them)
    text = text.replace('*', '')
    return text


def draw_compact_header(pdf):
    """Compact title block at the top of page 1 (not a dedicated cover page).
    The assignment caps the executive-summary PDF at 5 pages, so a full-page
    cover + a separate table-of-contents page are not affordable."""
    pdf.set_fill_color(15, 23, 42)
    pdf.rect(0, 0, 210, 24, 'F')

    pdf.set_y(28)
    pdf.set_x(20)
    pdf.set_font('Arial', 'B', 15)
    pdf.set_text_color(30, 58, 138)
    pdf.multi_cell(0, 7, 'RESTORAN YORUMLARINDAN MEMNUNİYET TAHMİNİ VE KAMPANYA KÂRLILIĞI ANALİZİ', 0, 'C')

    # multi_cell() can leave the cursor at the right margin after a centered
    # line; reset x explicitly before the next multi_cell or it has no room left.
    pdf.set_x(20)
    pdf.set_font('Arial', '', 10)
    pdf.set_text_color(71, 85, 105)
    pdf.multi_cell(0, 5.5, 'Yönetici Özeti Raporu · YBS 4. Sınıf — Python ile Veri Bilimi Dönem Sonu Projesi · 22 Haziran 2026', 0, 'C')

    pdf.ln(2)
    pdf.set_draw_color(226, 232, 240)
    pdf.set_line_width(0.5)
    pdf.line(20, pdf.get_y(), 190, pdf.get_y())
    pdf.ln(5)
    pdf.set_text_color(51, 65, 85)


def embed_image(pdf, alt_text, image_path):
    if not os.path.exists(image_path):
        pdf.set_font('Arial', 'I', 9)
        pdf.set_text_color(180, 60, 60)
        pdf.multi_cell(0, 6, f"[Görsel bulunamadı: {image_path}]", 0, 'C')
        pdf.set_text_color(51, 65, 85)
        return

    with Image.open(image_path) as im:
        px_w, px_h = im.size
    aspect = px_h / px_w

    # Figures are sized adaptively to their own aspect ratio so each one uses
    # as much of its available box as possible (tall multi-panel grids get
    # more height, wide single-axis charts get more width) while still
    # fitting the 5-page executive-summary budget.
    max_width_mm = 113.0
    max_height_mm = 86.0
    if aspect * max_width_mm <= max_height_mm:
        width_mm = max_width_mm
        height_mm = width_mm * aspect
    else:
        height_mm = max_height_mm
        width_mm = height_mm / aspect

    # Keep the figure (plus a little breathing room) on one page
    if pdf.get_y() + height_mm + 8 > pdf.page_break_trigger:
        pdf.add_page()

    x = (210 - width_mm) / 2
    y = pdf.get_y() + 2
    pdf.image(image_path, x=x, y=y, w=width_mm, h=height_mm)
    pdf.set_draw_color(226, 232, 240)
    pdf.set_line_width(0.3)
    pdf.rect(x, y, width_mm, height_mm)
    pdf.set_y(y + height_mm + 2)


INLINE_PATTERN = re.compile(r'\*\*(.+?)\*\*|\[([^\]]+)\]\((https?://[^)]+)\)')


def write_inline(pdf, text, line_height, font_size=10):
    """Writes a line handling **bold** spans and [text](url) as real,
    clickable PDF hyperlinks (rendered in link-blue), in any order/mix."""
    pos = 0
    for m in INLINE_PATTERN.finditer(text):
        if m.start() > pos:
            pdf.set_font('Arial', '', font_size)
            pdf.write(line_height, clean_markdown_formatting(text[pos:m.start()]))
        if m.group(1) is not None:
            pdf.set_font('Arial', 'B', font_size)
            pdf.write(line_height, clean_markdown_formatting(m.group(1)))
        else:
            link_text, url = m.group(2), m.group(3)
            pdf.set_font('Arial', '', font_size)
            pdf.set_text_color(37, 99, 235)
            pdf.write(line_height, clean_markdown_formatting(link_text), link=url)
            pdf.set_text_color(51, 65, 85)
        pos = m.end()
    if pos < len(text):
        pdf.set_font('Arial', '', font_size)
        pdf.write(line_height, clean_markdown_formatting(text[pos:]))


def draw_callout(pdf, content):
    pdf.ln(2)
    pdf.set_fill_color(239, 246, 255)
    pdf.set_draw_color(59, 130, 246)
    pdf.set_text_color(30, 64, 175)
    pdf.set_font('Arial', 'B', 9.5)
    pdf.set_left_margin(24)
    pdf.set_x(24)
    # Plain colored-background box (no manual side accent bar: a hand-drawn
    # rect would not know about page breaks that multi_cell may trigger on
    # long callouts, and ends up drifting onto the next page).
    pdf.multi_cell(166, 6, clean_markdown_formatting(content), 0, 'L', fill=True)
    pdf.set_left_margin(20)
    pdf.set_text_color(51, 65, 85)
    pdf.set_font('Arial', '', 10)
    pdf.ln(3)


def render_md_to_pdf():
    if not os.path.exists('PROJE_RAPORU.md'):
        print("HATA: 'PROJE_RAPORU.md' dosyası bulunamadı.")
        sys.exit(1)

    with open('PROJE_RAPORU.md', 'r', encoding='utf-8') as f:
        lines = f.readlines()

    pdf = YBSReportPDF(orientation='P', unit='mm', format='A4')
    pdf.set_margins(20, 20, 20)
    pdf.set_auto_page_break(auto=True, margin=20)

    font_path = "C:\\Windows\\Fonts\\arial.ttf"
    font_bold_path = "C:\\Windows\\Fonts\\arialbd.ttf"
    font_italic_path = "C:\\Windows\\Fonts\\ariali.ttf"
    if not os.path.exists(font_path) or not os.path.exists(font_bold_path):
        print("Uyarı: Windows Arial font dosyaları bulunamadı. Standart Helvetica kullanılacak (Türkçe karakter sorunları olabilir).")
        pdf.add_font('Arial', '', 'helvetica', uni=True)
        pdf.add_font('Arial', 'B', 'helveticaB', uni=True)
    else:
        pdf.add_font('Arial', '', font_path)
        pdf.add_font('Arial', 'B', font_bold_path)
        if os.path.exists(font_italic_path):
            pdf.add_font('Arial', 'I', font_italic_path)

    # Compact title block at the top of page 1; content follows immediately
    # below on the same page (no dedicated cover or table-of-contents page —
    # the assignment caps this executive summary at 5 pages total).
    pdf.add_page()
    draw_compact_header(pdf)
    pdf.set_font('Arial', '', 10)
    pdf.set_text_color(51, 65, 85)

    in_table = False
    in_code_fence = False
    skip_next_paragraph = False
    table_lines = []
    image_pattern = re.compile(r'^!\[([^\]]*)\]\(([^)]+)\)$')

    for line in lines:
        line_strip = line.strip()

        # Track fenced code blocks (e.g. ```mermaid ... ```) and skip their content entirely
        if line_strip.startswith('```'):
            in_code_fence = not in_code_fence
            continue
        if in_code_fence:
            continue

        if line_strip == '---' or line_strip == '***':
            pdf.ln(3)
            pdf.set_draw_color(226, 232, 240)
            pdf.set_line_width(0.5)
            pdf.line(20, pdf.get_y(), 190, pdf.get_y())
            pdf.ln(3)
            continue

        # Images
        img_match = image_pattern.match(line_strip)
        if img_match:
            alt_text, img_path = img_match.groups()
            embed_image(pdf, alt_text, img_path)
            continue
        if line_strip.startswith('*Şekil'):
            pdf.set_x(20)
            pdf.set_font('Arial', 'I', 9)
            pdf.set_text_color(100, 116, 139)
            pdf.multi_cell(170, 5.2, clean_markdown_formatting(line_strip), 0, 'C')
            pdf.set_font('Arial', '', 10)
            pdf.set_text_color(51, 65, 85)
            pdf.ln(2.5)
            continue

        # Tables
        if line_strip.startswith('|'):
            in_table = True
            table_lines.append(line_strip)
            continue
        elif in_table and not line_strip.startswith('|'):
            in_table = False
            table_rows = []
            for t_line in table_lines:
                cells = [c.strip() for c in t_line.split('|')[1:-1]]
                if all(c.startswith(':') or c.startswith('-') or c.endswith(':') for c in cells if c):
                    continue
                table_rows.append(cells)

            if table_rows:
                for r_idx in range(len(table_rows)):
                    for c_idx in range(len(table_rows[r_idx])):
                        table_rows[r_idx][c_idx] = clean_markdown_formatting(table_rows[r_idx][c_idx])

                col_count = len(table_rows[0])
                pdf.set_font('Arial', '', 8 if col_count > 6 else 9)

                pdf.set_draw_color(203, 213, 225)
                with pdf.table(line_height=5.5, text_align='CENTER') as table:
                    for r_idx, row in enumerate(table_rows):
                        row_cells = table.row()
                        for c_idx, cell in enumerate(row):
                            if r_idx == 0:
                                pdf.set_font('Arial', 'B', pdf.font_size_pt)
                                pdf.set_text_color(30, 58, 138)
                                pdf.set_fill_color(241, 245, 249)
                            else:
                                if "**" in table_lines[r_idx]:
                                    pdf.set_font('Arial', 'B', pdf.font_size_pt)
                                else:
                                    pdf.set_font('Arial', '', pdf.font_size_pt)
                                pdf.set_text_color(51, 65, 85)
                                pdf.set_fill_color(255, 255, 255)
                            row_cells.cell(cell)
                pdf.ln(3)
                pdf.set_font('Arial', '', 10)
                pdf.set_text_color(51, 65, 85)

            table_lines = []

        # Headings (no forced page breaks: this report must fit in 5 pages,
        # so sections flow continuously and only break where content overflows)
        if line_strip.startswith('## '):
            title = clean_markdown_formatting(line_strip[3:])
            pdf.ln(3)
            pdf.start_section(title, level=0)
            pdf.set_font('Arial', 'B', 13)
            pdf.set_text_color(30, 58, 138)
            pdf.multi_cell(0, 7, title, 0, 'L')
            pdf.set_font('Arial', '', 10)
            pdf.set_text_color(51, 65, 85)
            pdf.ln(1.5)
            continue
        elif line_strip.startswith('### '):
            title = clean_markdown_formatting(line_strip[4:])
            pdf.start_section(title, level=1)
            pdf.ln(2)
            pdf.set_font('Arial', 'B', 11)
            pdf.set_text_color(37, 99, 235)
            pdf.multi_cell(0, 6, title, 0, 'L')
            pdf.set_font('Arial', '', 10)
            pdf.set_text_color(51, 65, 85)
            pdf.ln(1)
            continue
        elif line_strip.startswith('# '):
            # The document's own top-level title and the subtitle/date line right
            # after it are already shown in the compact header; skip both here.
            skip_next_paragraph = True
            continue

        if skip_next_paragraph and line_strip:
            # Wait for the actual subtitle text (blank lines in between don't count)
            skip_next_paragraph = False
            continue

        # Blockquote callouts (e.g. "> **Önemli:** ..."), excluding GitHub alert markers
        if line_strip.startswith('> [!'):
            continue
        if line_strip.startswith('> '):
            draw_callout(pdf, line_strip[2:])
            continue

        # Bullet list items
        if line_strip.startswith('* ') or line_strip.startswith('- '):
            pdf.set_x(25)
            pdf.set_font('Arial', 'B', 10)
            pdf.write(5.4, "• ")
            pdf.set_font('Arial', '', 10)
            write_inline(pdf, line_strip[2:], 5.2)
            pdf.ln(5.2)
            continue

        # Standard paragraphs (handles inline **bold**, [text](url) links, and numbered list items)
        if line_strip:
            write_inline(pdf, line_strip, 5.2)
            pdf.ln(5.8)
        else:
            pdf.ln(2.5)

    pdf_output_path = 'reports/PROJE_RAPORU.pdf'
    pdf.output(pdf_output_path)
    print(f"Rapor başarıyla PDF formatında kaydedildi: {pdf_output_path}")


if __name__ == '__main__':
    render_md_to_pdf()
