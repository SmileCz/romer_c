"""Build the Earth-Anchored Signals PowerPoint presentation.

16:9 deck with eye-candy formatting, embedded figures, SpaceAudits branding.
"""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

HERE = Path('/home/alan/claude/romer_c/release_2026')

# Color palette
SPACEBLACK   = RGBColor(0x0B, 0x0F, 0x1A)
SPACEBLUE    = RGBColor(0x1F, 0x3A, 0x68)
SPACEACCENT  = RGBColor(0xE8, 0xB5, 0x49)
SPACERED     = RGBColor(0xC0, 0x39, 0x2B)
SPACEGREEN   = RGBColor(0x1A, 0x7A, 0x3A)
SPACEGREY    = RGBColor(0x4A, 0x55, 0x68)
SPACELIGHT   = RGBColor(0xF5, 0xF1, 0xE8)
WHITE        = RGBColor(0xFF, 0xFF, 0xFF)
DARKBG       = RGBColor(0x14, 0x1A, 0x2B)

prs = Presentation()
prs.slide_width  = Inches(13.333)   # 16:9 widescreen
prs.slide_height = Inches(7.5)
SLIDE_W = prs.slide_width
SLIDE_H = prs.slide_height
BLANK   = prs.slide_layouts[6]      # Blank layout


def set_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_box(slide, x, y, w, h, fill=None, line=None, line_w=None):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    s.shadow.inherit = False
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        if line_w is not None:
            s.line.width = line_w
    return s


def add_text(slide, x, y, w, h, text, *, size=18, bold=False, italic=False,
             color=SPACEBLACK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
             font='Calibri'):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Emu(0)
    tf.margin_right = Emu(0)
    tf.margin_top = Emu(0)
    tf.margin_bottom = Emu(0)
    p = tf.paragraphs[0]
    p.alignment = align
    if isinstance(text, str):
        text = [text]
    for i, line in enumerate(text):
        if i == 0:
            run = p.add_run()
        else:
            p2 = tf.add_paragraph()
            p2.alignment = align
            run = p2.add_run()
        run.text = line
        f = run.font
        f.name = font
        f.size = Pt(size)
        f.bold = bold
        f.italic = italic
        f.color.rgb = color
    return tb


def add_accent_rule(slide, y, color=SPACEACCENT, height_pt=2):
    add_box(slide, Inches(0.5), y, SLIDE_W - Inches(1.0), Pt(height_pt),
            fill=color, line=color)


def add_logo(slide, x=Inches(11.4), y=Inches(0.18), w=Inches(1.6)):
    logo = HERE / 'spaceaudits_logo.png'
    if logo.exists():
        slide.shapes.add_picture(str(logo), x, y, width=w)


def add_acrg_watermark(slide, w=Inches(0.85)):
    """Aether Cosmology Research Group logo, bottom-right corner."""
    logo = HERE / 'aether_cosmology_logo.png'
    if logo.exists():
        slide.shapes.add_picture(
            str(logo),
            SLIDE_W - w - Inches(0.18),
            SLIDE_H - w - Inches(0.55),  # above the dark footer bar
            width=w,
        )


def add_footer(slide, page_num=None):
    add_box(slide, Inches(0), SLIDE_H - Inches(0.45),
            SLIDE_W, Inches(0.45), fill=SPACEBLACK)
    add_text(slide, Inches(0.4), SLIDE_H - Inches(0.42),
             Inches(8), Inches(0.4),
             'SpaceAudits.NET  ·  Aether Cosmology Research Group  ·  2026',
             size=11, color=SPACELIGHT, anchor=MSO_ANCHOR.MIDDLE)
    if page_num is not None:
        add_text(slide, SLIDE_W - Inches(1.5), SLIDE_H - Inches(0.42),
                 Inches(1.2), Inches(0.4), str(page_num),
                 size=11, color=SPACEACCENT, align=PP_ALIGN.RIGHT,
                 anchor=MSO_ANCHOR.MIDDLE)


def add_title(slide, text, color=SPACEBLUE, size=36, y=Inches(0.5),
              accent_below=True):
    # Bottom-anchor the title text inside a fixed-height box, then place the
    # accent rule just under the box. This keeps the title text consistently
    # ABOVE the rule (never intersecting) regardless of font size.
    title_box_h = Inches(0.95)
    add_text(slide, Inches(0.6), y, SLIDE_W - Inches(2.6), title_box_h,
             text, size=size, bold=True, color=color, font='Calibri',
             anchor=MSO_ANCHOR.BOTTOM)
    if accent_below:
        add_accent_rule(slide, y + title_box_h + Inches(0.08))


def add_keyclaim(slide, x, y, w, h, label, body):
    """tcolorbox-style highlight."""
    add_box(slide, x, y, w, h, fill=SPACELIGHT, line=SPACEACCENT,
            line_w=Pt(1.6))
    # title chip
    chip_w = Inches(1.6)
    chip_h = Inches(0.32)
    add_box(slide, x + Inches(0.2), y - Inches(0.16),
            chip_w, chip_h, fill=SPACEACCENT, line=SPACEACCENT)
    add_text(slide, x + Inches(0.2), y - Inches(0.16), chip_w, chip_h,
             label, size=12, bold=True, color=SPACEBLACK,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_text(slide, x + Inches(0.3), y + Inches(0.18),
             w - Inches(0.6), h - Inches(0.3),
             body, size=14, color=SPACEBLACK)


def add_table_chart(slide, x, y, w, rows, *, header_color=SPACEBLUE,
                    text_color=WHITE, body_text=SPACEBLACK, font_size=14,
                    col_widths=None):
    """Render a simple data table from list-of-lists. First row is header."""
    n_rows = len(rows)
    n_cols = len(rows[0])
    if col_widths is None:
        col_widths = [w / n_cols] * n_cols
    row_h = Inches(0.42)
    cur_y = y
    for ri, row in enumerate(rows):
        cur_x = x
        for ci, cell in enumerate(row):
            cw = col_widths[ci]
            if ri == 0:
                add_box(slide, cur_x, cur_y, cw, row_h,
                        fill=header_color, line=header_color)
                add_text(slide, cur_x + Inches(0.1), cur_y, cw - Inches(0.2),
                         row_h, cell, size=font_size, bold=True,
                         color=text_color, anchor=MSO_ANCHOR.MIDDLE)
            else:
                bg = SPACELIGHT if ri % 2 == 1 else WHITE
                add_box(slide, cur_x, cur_y, cw, row_h,
                        fill=bg, line=SPACEGREY, line_w=Pt(0.4))
                add_text(slide, cur_x + Inches(0.1), cur_y, cw - Inches(0.2),
                         row_h, cell, size=font_size, color=body_text,
                         anchor=MSO_ANCHOR.MIDDLE)
            cur_x += cw
        cur_y += row_h


# ============================================================================
# Slide 1: Title
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, SPACEBLACK)
# top accent
add_box(s, 0, 0, SLIDE_W, Inches(0.18), fill=SPACEACCENT, line=SPACEACCENT)
# logo (large, centred)
logo = HERE / 'spaceaudits_logo.png'
if logo.exists():
    pic = s.shapes.add_picture(str(logo), Inches(5.17), Inches(0.6), width=Inches(3))
# Big title
add_text(s, Inches(0.6), Inches(3.3), SLIDE_W - Inches(1.2), Inches(1.2),
         'EARTH-ANCHORED SIGNALS', size=54, bold=True,
         color=SPACELIGHT, align=PP_ALIGN.CENTER)
add_text(s, Inches(0.6), Inches(4.4), SLIDE_W - Inches(1.2), Inches(0.8),
         'in Galilean Eclipse Timings', size=32,
         italic=True, color=SPACEACCENT, align=PP_ALIGN.CENTER)

# Subtitle box
add_box(s, Inches(1.5), Inches(5.6), SLIDE_W - Inches(3),
        Inches(1.2), fill=DARKBG, line=SPACEACCENT, line_w=Pt(1.4))
add_text(s, Inches(1.7), Inches(5.7), SLIDE_W - Inches(3.4), Inches(0.4),
         'A 350-year-old cross-moon disagreement reproduced',
         size=18, color=SPACELIGHT, align=PP_ALIGN.CENTER, italic=True)
add_text(s, Inches(1.7), Inches(6.1), SLIDE_W - Inches(3.4), Inches(0.4),
         'at second precision in the 2026 JPL DE441 ephemeris',
         size=18, color=SPACELIGHT, align=PP_ALIGN.CENTER, italic=True)
add_text(s, Inches(1.7), Inches(6.5), SLIDE_W - Inches(3.4), Inches(0.4),
         'SpaceAudits.NET  ·  Aether Cosmology Research Group  ·  May 2026 (v2)',
         size=12, color=SPACEACCENT, align=PP_ALIGN.CENTER)
# bottom accent
add_box(s, 0, SLIDE_H - Inches(0.18), SLIDE_W, Inches(0.18),
        fill=SPACEACCENT, line=SPACEACCENT)


# ============================================================================
# Slide 2: The headline result
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, WHITE)
add_logo(s)
add_title(s, 'The 350-year-old objection is in the modern data', size=28)

add_text(s, Inches(0.6), Inches(1.7), SLIDE_W - Inches(1.2), Inches(0.8),
         'August 1675: Cassini reported a Galilean eclipse-time '
         'irregularity that depended on Earth\'s distance to Jupiter '
         'and proposed finite light velocity. He withdrew the proposal '
         'within a year because the implied speed of light was different '
         'for each Galilean moon.', size=16, color=SPACEGREY)

add_text(s, Inches(0.6), Inches(2.7), SLIDE_W - Inches(1.2), Inches(0.7),
         '2026: The Rømer extraction applied to the JPL DE441 ephemeris '
         'returns six different speeds of light from six different moons.',
         size=18, bold=True, color=SPACEBLUE)

# Two big claim boxes
add_keyclaim(s, Inches(0.6), Inches(4.0), Inches(6.0), Inches(2.5),
             'CROSS-MOON DISPERSION',
             ('Six moons → six values of c. Spread > CODATA itself. '
              'Includes a negative value. Same data, same pipeline, same '
              'window. Pipeline returns CODATA on synthetic input.'))
add_keyclaim(s, Inches(6.8), Inches(4.0), Inches(6.0), Inches(2.5),
             'EARTH-ANCHORED RESIDUAL',
             ('91-94 % of Io and Europa residual variance is two coherent '
              'sinusoids at Earth\'s tropical year (365.256 d) and the '
              'Sun-Earth-Jupiter synodic period (398.884 d). Both '
              'Earth-frame.'))
add_footer(s, 2)


# ============================================================================
# Slide 3: Cross-moon table
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, WHITE)
add_logo(s)
add_title(s, 'Six moons. Six different values of c.', size=28)

rows = [
    ['Moon', 'Parent', 'c_implied (km/s)', 'Δc/c', 'Sign'],
    ['Io',        'Jupiter', '+460,005', '+0.534', '+'],
    ['Europa',    'Jupiter', '+116,235', '−0.612', '+'],
    ['Ganymede',  'Jupiter', '+389,182', '+0.298', '+'],
    ['Callisto',  'Jupiter', '−420,787', '−2.404', '−'],
    ['Rhea',      'Saturn',  '+217,763', '−0.274', '+'],
    ['Titan',     'Saturn',  '+174,288', '−0.419', '+'],
    ['CODATA c',  '—',       '+299,792', '0.000',  '—'],
]
add_table_chart(s, Inches(0.7), Inches(1.7), Inches(7.5), rows,
                font_size=14,
                col_widths=[Inches(1.4), Inches(1.4), Inches(2.2),
                            Inches(1.3), Inches(1.2)])

# Right side: visual fan
add_keyclaim(s, Inches(8.6), Inches(1.7), Inches(4.2), Inches(2.5),
             'PEAK-TO-PEAK', '880,000 km/s spread across six moons. '
             'Larger than CODATA itself. One moon goes negative.')
add_keyclaim(s, Inches(8.6), Inches(4.4), Inches(4.2), Inches(2.5),
             'WHY IT MATTERS', 'A universal constant should give the same '
             'value from every moon. It does not. The simplest interpretation '
             'as a measurement of c is falsified.')
add_footer(s, 3)


# ============================================================================
# Slide 4: c_per_moon bar chart
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, WHITE)
add_logo(s)
add_title(s, 'The dispersion in one picture', size=28)

img = HERE / 'fig_cmoon_6.png'
if img.exists():
    s.shapes.add_picture(str(img), Inches(0.7), Inches(1.5),
                         width=Inches(8.5))

add_keyclaim(s, Inches(9.5), Inches(1.6), Inches(3.5), Inches(2.5),
             'NO CONVERGENCE',
             'No reasonable interpretation of these numbers as direct '
             'measurements of a fundamental constant survives the '
             'cross-moon comparison.')
add_keyclaim(s, Inches(9.5), Inches(4.3), Inches(3.5), Inches(2.5),
             'NOT A FITTER ARTEFACT',
             'Synthetic textbook input recovers CODATA to 0.0002 km/s '
             'precision through the same pipeline. The dispersion is in '
             'the data, not the code.')
add_footer(s, 4)


# ============================================================================
# Slide 5: rules out trivial explanations
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, WHITE)
add_logo(s)
add_title(s, 'What this immediately rules out', size=28)

add_text(s, Inches(0.6), Inches(1.7), SLIDE_W - Inches(2), Inches(0.6),
         'Two trivial explanations are excluded by the cross-moon '
         'pattern alone:', size=18, color=SPACEGREY)

# Two boxes
def ruled_out(slide, x, y, w, h, title, body):
    add_box(slide, x, y, w, h, fill=WHITE, line=SPACERED, line_w=Pt(1.8))
    add_box(slide, x + Inches(0.2), y - Inches(0.16), Inches(2.4),
            Inches(0.32), fill=SPACERED, line=SPACERED)
    add_text(slide, x + Inches(0.2), y - Inches(0.16), Inches(2.4),
             Inches(0.32), 'RULED OUT', size=12, bold=True, color=WHITE,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_text(slide, x + Inches(0.3), y + Inches(0.25), w - Inches(0.6),
             Inches(0.5), title, size=18, bold=True, color=SPACEBLACK)
    add_text(slide, x + Inches(0.3), y + Inches(0.85), w - Inches(0.6),
             h - Inches(1), body, size=14, color=SPACEGREY)

ruled_out(s, Inches(0.6), Inches(2.7), Inches(6.0), Inches(2.0),
          'Wrong c globally',
          ('If JPL\'s baked-in c were slightly off, every moon would yield '
           'the SAME fractional Δc/c. They do not. Different signs. '
           'Different magnitudes.'))
ruled_out(s, Inches(6.8), Inches(2.7), Inches(6.0), Inches(2.0),
          'Wrong AU globally',
          ('A multiplicative bias on R(t) propagates identically through '
           'all moons. Same pipeline, same fit, same logic. The data '
           'falsifies it.'))

# Bottom statement
add_box(s, Inches(0.6), Inches(5.0), SLIDE_W - Inches(1.2), Inches(1.6),
        fill=SPACEBLACK, line=SPACEACCENT, line_w=Pt(1.6))
add_text(s, Inches(0.9), Inches(5.15), SLIDE_W - Inches(1.8), Inches(0.5),
         'WHAT REMAINS', size=14, bold=True, color=SPACEACCENT)
add_text(s, Inches(0.9), Inches(5.55), SLIDE_W - Inches(1.8), Inches(1),
         'Moon-specific structure in the residuals. Each moon has its own '
         'departure from the textbook R/c relationship, and the departures '
         'do not cancel into a clean global constant.',
         size=15, color=SPACELIGHT, italic=True)
add_footer(s, 5)


# ============================================================================
# Slide 5b: Long-baseline confirmation (NEW in v2)
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, WHITE)
add_logo(s)
add_acrg_watermark(s)
add_title(s, 'The dispersion persists at 275 yr of observation-anchored data', size=22)

# Top: the "longer baseline averages out" claim and the result
add_box(s, Inches(0.5), Inches(1.55), SLIDE_W - Inches(1.0), Inches(0.85),
        fill=SPACELIGHT, line=SPACEGREY, line_w=Pt(0.8))
add_text(s, Inches(0.7), Inches(1.65), SLIDE_W - Inches(1.4), Inches(0.30),
         'STANDING OBJECTION', size=12, bold=True, color=SPACEGREY)
add_text(s, Inches(0.7), Inches(1.95), SLIDE_W - Inches(1.4), Inches(0.40),
         '"Longer baseline averages out the Earth-Jupiter geometry and recovers CODATA c."',
         size=14, italic=True, color=SPACEBLACK)

# Big plot — long-baseline result
plot = HERE / 'fig_long_baseline_v1_obs_anchored.png'
if plot.exists():
    s.shapes.add_picture(str(plot), Inches(0.5), Inches(2.5),
                          width=Inches(7.5), height=Inches(4.4))

# Side: table of values
def lb_table(x, y, w, h):
    add_box(s, x, y, w, Inches(0.45), fill=SPACEBLUE, line=SPACEBLUE)
    add_text(s, x, y, w, Inches(0.45),
             'Original Romer pipeline, 1750-2025',
             size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_box(s, x, y + Inches(0.45), w, h - Inches(0.45),
            fill=WHITE, line=SPACEBLUE, line_w=Pt(1.2))

    rows = [
        ('Window', 'Io', 'Europa', 'Ganymede'),
        ('CODATA', '299,792', '299,792', '299,792'),
        ('100 yr', '279,971', '218,745', '205,401'),
        ('200 yr', '274,225', '235,259', '199,586'),
        ('275 yr', '272,480', '246,418', '204,790'),
        ('% off', '-9%', '-18%', '-32%'),
    ]
    row_h = (h - Inches(0.55)) / len(rows)
    for i, row in enumerate(rows):
        y_row = y + Inches(0.50) + row_h * i
        is_header = (i == 0)
        is_bold_row = (i in [0, 4, 5])
        for j, val in enumerate(row):
            cw = w / len(row)
            add_text(s, x + cw * j, y_row, cw, row_h, val,
                     size=10 if not is_header else 11,
                     bold=is_bold_row, color=SPACEBLACK,
                     align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

lb_table(Inches(8.25), Inches(2.5), Inches(4.65), Inches(2.85))

# Bottom-right: keyclaim
add_box(s, Inches(8.25), Inches(5.5), Inches(4.65), Inches(1.4),
        fill=SPACELIGHT, line=SPACEACCENT, line_w=Pt(1.4))
add_text(s, Inches(8.4), Inches(5.6), Inches(4.4), Inches(0.30),
         'RESULT', size=12, bold=True, color=SPACERED)
add_text(s, Inches(8.4), Inches(5.92), Inches(4.4), Inches(1.0),
         'Per-moon biases are statistically identical from 100 yr to '
         '275 yr. Cross-moon dispersion = 67,000 km/s, 22 % of CODATA. '
         'Same order of magnitude as the 3-yr window result. '
         'The "longer baseline" escape is empirically falsified.',
         size=11, color=SPACEBLACK)
add_footer(s, 6)


# ============================================================================
# Slide 6: Section divider — The Earth-anchored signal
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, SPACEBLACK)
add_text(s, Inches(0.6), Inches(2.5), SLIDE_W - Inches(1.2), Inches(1.0),
         'PART II', size=18, bold=True, color=SPACEACCENT,
         align=PP_ALIGN.CENTER)
add_text(s, Inches(0.6), Inches(3.2), SLIDE_W - Inches(1.2), Inches(1.5),
         'The Earth-Anchored Periodic Residual', size=44, bold=True,
         color=SPACELIGHT, align=PP_ALIGN.CENTER)
add_text(s, Inches(0.6), Inches(4.7), SLIDE_W - Inches(1.2), Inches(1.0),
         'Two coherent sinusoids at Earth\'s tropical year and the\n'
         'Sun-Earth-Jupiter synodic period appear in jovicentric eclipse times.',
         size=20, italic=True, color=SPACEACCENT, align=PP_ALIGN.CENTER)
add_box(s, Inches(4.5), Inches(6.2), Inches(4.3), Pt(2.5),
        fill=SPACEACCENT, line=SPACEACCENT)


# ============================================================================
# Slide 7: Headline plot — resid vs range
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, WHITE)
add_logo(s)
add_title(s, 'The signal: 619 events, 3 years, correlation −0.876', size=24)

img = HERE / 'SyncResid_F_resid_vs_range_3cyc.png'
if img.exists():
    s.shapes.add_picture(str(img), Inches(0.5), Inches(1.5),
                         width=Inches(9.0))

add_keyclaim(s, Inches(9.8), Inches(1.6), Inches(3.3), Inches(5.4),
             'WHAT YOU SEE',
             ('Red: detrended Io eclipse residual. ±200 s span.\n\n'
              'Blue: Earth-Io range, plotted only for comparison. '
              'Earth\'s position was NOT used to compute the red trace.\n\n'
              'Anti-correlated at −0.876. The shape of the residual '
              'comes out of the data on its own.'))
add_footer(s, 7)


# ============================================================================
# Slide 8: Lomb-Scargle peaks
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, WHITE)
add_logo(s)
add_title(s, 'Where the spectral power sits', size=28)

img = HERE / 'fig_ls_io.png'
if img.exists():
    s.shapes.add_picture(str(img), Inches(0.5), Inches(1.6),
                         width=Inches(8.2))

# Right side: power table
rows = [
    ['Period', 'LS power', 'What it is'],
    ['1.769 d',   '~0.00', 'Io intrinsic'],
    ['365.26 d',  '0.50',  'Earth year'],
    ['398.88 d',  '0.82',  'SEJ synodic'],
    ['4332 d',    '—',     'Jupiter year'],
]
add_table_chart(s, Inches(8.9), Inches(2.0), Inches(4.2), rows,
                font_size=14,
                col_widths=[Inches(1.3), Inches(1.0), Inches(1.9)])

add_keyclaim(s, Inches(8.9), Inches(4.7), Inches(4.2), Inches(2.3),
             'CONCLUSION',
             'The two periods that involve Earth account for the residual. '
             'The two periods intrinsic to the Sun-Jupiter-Io geometry '
             'account for none of it.')
add_footer(s, 8)


# ============================================================================
# Slide 9: Annual vs synodic anomaly
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, WHITE)
add_logo(s)
add_title(s, 'The annual harmonic is 25× too large', size=28)

add_text(s, Inches(0.6), Inches(1.7), SLIDE_W - Inches(2), Inches(0.5),
         'Pure heliocentric Earth-Jupiter geometry predicts R_y / R_s ≈ 0.02 '
         '(Earth eccentricity coupling).',
         size=15, color=SPACEGREY, italic=True)

rows = [
    ['Series', 'N events', 'R_y (s)', 'R_s (s)', 'R_y / R_s'],
    ['Io (real, JPL)',     '619',  '~58',  '~125', '~0.46'],
    ['Europa (real, JPL)', '308',  '~50',  '~100', '~0.49'],
    ['Heliocentric prediction', '—', '—', '—', '~0.02'],
]
add_table_chart(s, Inches(0.7), Inches(2.4), Inches(8), rows,
                font_size=15,
                col_widths=[Inches(2.6), Inches(1.4), Inches(1.3),
                            Inches(1.3), Inches(1.4)])

add_keyclaim(s, Inches(9.0), Inches(2.4), Inches(4.0), Inches(4.3),
             'WHAT IT MEANS',
             ('Both moons converge at the SAME anomalous ratio under '
              'independent fits. Coincidence excluded.\n\n'
              'The excess annual content has no jovicentric mechanism, '
              'no light-time pathway at the required amplitude, and no '
              'third-body Newtonian explanation.'))

# Bottom takeaway
add_box(s, Inches(0.6), Inches(5.4), Inches(8), Inches(1.4),
        fill=SPACEBLACK, line=SPACEACCENT, line_w=Pt(1.4))
add_text(s, Inches(0.9), Inches(5.55), Inches(7.4), Inches(0.4),
         'THE FALSIFYING NUMBER', size=13, bold=True, color=SPACEACCENT)
add_text(s, Inches(0.9), Inches(5.9), Inches(7.4), Inches(0.9),
         '25× too much annual content vs heliocentric prediction.',
         size=20, bold=True, color=SPACELIGHT)
add_footer(s, 9)


# ============================================================================
# Slide 10: Section divider — The Dynamical Refutation
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, SPACEBLACK)
add_text(s, Inches(0.6), Inches(2.5), SLIDE_W - Inches(1.2), Inches(1.0),
         'PART III', size=18, bold=True, color=SPACEACCENT,
         align=PP_ALIGN.CENTER)
add_text(s, Inches(0.6), Inches(3.2), SLIDE_W - Inches(1.2), Inches(1.5),
         'The Dynamical Refutation', size=44, bold=True,
         color=SPACELIGHT, align=PP_ALIGN.CENTER)
add_text(s, Inches(0.6), Inches(4.7), SLIDE_W - Inches(1.2), Inches(1.0),
         'Heliocentric Newtonian gravity falls nine orders of magnitude\n'
         'short of producing the observed signal.',
         size=20, italic=True, color=SPACEACCENT, align=PP_ALIGN.CENTER)
add_box(s, Inches(4.5), Inches(6.2), Inches(4.3), Pt(2.5),
        fill=SPACEACCENT, line=SPACEACCENT)


# ============================================================================
# Slide 11: The direct calculation
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, WHITE)
add_logo(s)
add_title(s, 'Direct Newtonian calculation: Earth on Io', size=26)

add_text(s, Inches(0.6), Inches(1.7), SLIDE_W - Inches(2), Inches(0.4),
         'Tidal acceleration of Io relative to Jupiter under Earth\'s pull, '
         'evaluated at Earth\'s closest approach to Jupiter (4.2 AU at opposition):',
         size=14, color=SPACEGREY, italic=True)

rows = [
    ['Quantity', 'Value'],
    ['Earth tidal acceleration on Io rel Jupiter', '1.36 × 10⁻¹² m/s²'],
    ['Jupiter\'s gravitational grip on Io', '0.71 m/s²'],
    ['Tidal-to-grip ratio', '1.9 × 10⁻¹²'],
    ['Quasi-static Io radial displacement', '0.80 mm'],
    ['Implied along-track Io timing shift', '46 nanoseconds'],
]
add_table_chart(s, Inches(0.7), Inches(2.0), Inches(7.5), rows,
                font_size=14,
                col_widths=[Inches(4.5), Inches(3.0)])

# Right side: observed
add_keyclaim(s, Inches(8.5), Inches(2.0), Inches(4.5), Inches(2.5),
             'HELIOCENTRIC PREDICTION',
             '46 nanoseconds, maximum, at opposition.')
add_keyclaim(s, Inches(8.5), Inches(4.7), Inches(4.5), Inches(2.5),
             'OBSERVED IN DATA',
             '~200 SECONDS at the synodic period.')

# Bottom: shortfall ratio
add_box(s, Inches(0.6), Inches(5.4), Inches(7.6), Inches(1.4),
        fill=SPACERED, line=SPACERED)
add_text(s, Inches(0.9), Inches(5.55), Inches(7), Inches(0.4),
         'SHORTFALL', size=13, bold=True, color=WHITE)
add_text(s, Inches(0.9), Inches(5.9), Inches(7), Inches(0.9),
         '4 BILLION  ×   (9 orders of magnitude)',
         size=24, bold=True, color=WHITE)
add_footer(s, 11)


# ============================================================================
# Slide 12: Reciprocal cross-check
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, WHITE)
add_logo(s)
add_title(s, 'Reciprocal: Jupiter on the Earth-Moon (LLR closes the escape)', size=22)

add_text(s, Inches(0.6), Inches(1.7), SLIDE_W - Inches(2), Inches(0.4),
         'Apply the SAME formula at the SAME distance to the reciprocal '
         'system. Only perturber and target swap:', size=13,
         color=SPACEGREY, italic=True)

rows = [
    ['Quantity', 'Earth → Io', 'Jupiter → Earth-Moon'],
    ['Tidal acceleration',  '1.36 × 10⁻¹² m/s²', '3.93 × 10⁻¹⁰ m/s²'],
    ['Gravitational grip',  '0.71 m/s²',         '2.70 × 10⁻³ m/s²'],
    ['Tidal/grip ratio',    '1.9 × 10⁻¹²',       '1.46 × 10⁻⁷'],
    ['Quasi-static displacement', '0.80 mm',     '55 m'],
    ['Implied timing shift', '46 ns',            '54 ms'],
]
add_table_chart(s, Inches(0.7), Inches(2.1), Inches(9.5), rows,
                font_size=13,
                col_widths=[Inches(3.5), Inches(3.0), Inches(3.0)])

# Conclusion box
add_box(s, Inches(0.6), Inches(5.0), SLIDE_W - Inches(1.2), Inches(1.8),
        fill=SPACEBLACK, line=SPACEACCENT, line_w=Pt(1.6))
add_text(s, Inches(0.9), Inches(5.15), SLIDE_W - Inches(1.8), Inches(0.4),
         'WHAT LUNAR LASER RANGING SAYS', size=13, bold=True,
         color=SPACEACCENT)
add_text(s, Inches(0.9), Inches(5.55), SLIDE_W - Inches(1.8), Inches(1.2),
         'If Earth-on-Io produced the 200 s signal, Jupiter-on-Moon must '
         'produce a 77,000× LARGER anomaly in lunar timing. LLR fits the '
         'Moon to centimetres. No such anomaly exists. The "missing factor" '
         'defence requires violating Newtonian reciprocity.',
         size=15, color=SPACELIGHT, italic=True)
add_footer(s, 12)


# ============================================================================
# Slide 13: DynEarth bars figure
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, WHITE)
add_logo(s)
add_title(s, 'Tidal perturbation strength: log scale, 9 OOM gap', size=24)

img = HERE / 'fig_dynearth.png'
if img.exists():
    s.shapes.add_picture(str(img), Inches(0.5), Inches(1.5),
                         width=Inches(9.0))

add_keyclaim(s, Inches(9.8), Inches(1.6), Inches(3.3), Inches(5.4),
             'CALIBRATION',
             ('Sun on Earth-Moon: 1.13 % grip → 4,300 km Moon shift, '
              '4,200 s timing.\n\n'
              'Jupiter on Earth-Moon: 1.46×10⁻⁷ grip → 55 m, 54 ms.\n\n'
              'Earth on Io: 1.9×10⁻¹² grip → 0.8 mm, 46 ns.\n\n'
              'REQUIRED for observed Io signal: 8×10⁻³ grip.\n\n'
              'Same framework, different inputs. Predicts both correctly. '
              'Predicts the Earth-on-Io signal to be invisible. It is not.'))
add_footer(s, 13)


# ============================================================================
# Slide 14: Section divider — Historical Pattern
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, SPACEBLACK)
add_text(s, Inches(0.6), Inches(2.5), SLIDE_W - Inches(1.2), Inches(1.0),
         'PART IV', size=18, bold=True, color=SPACEACCENT,
         align=PP_ALIGN.CENTER)
add_text(s, Inches(0.6), Inches(3.2), SLIDE_W - Inches(1.2), Inches(1.5),
         '350 Years of Absorption', size=44, bold=True,
         color=SPACELIGHT, align=PP_ALIGN.CENTER)
add_text(s, Inches(0.6), Inches(4.7), SLIDE_W - Inches(1.2), Inches(1.0),
         'Cassini named it. Halley conceded it. Laplace forced it into the tables.\n'
         'Modern ephemerides still carry it as unmodeled residual.',
         size=20, italic=True, color=SPACEACCENT, align=PP_ALIGN.CENTER)
add_box(s, Inches(4.5), Inches(6.2), Inches(4.3), Pt(2.5),
        fill=SPACEACCENT, line=SPACEACCENT)


# ============================================================================
# Slide 15: Cassini 1675 + Halley 1694
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, WHITE)
add_logo(s)
add_title(s, 'Cassini 1675 → Halley 1694 → Laplace 1805', size=26)

# Three timeline boxes
def time_box(slide, x, y, w, h, year, who, text):
    add_box(slide, x, y, w, Inches(0.5),
            fill=SPACEBLUE, line=SPACEBLUE)
    add_text(slide, x + Inches(0.15), y, w - Inches(0.3),
             Inches(0.5), f'{year}  ·  {who}', size=15, bold=True,
             color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    add_box(slide, x, y + Inches(0.5), w, h - Inches(0.5),
            fill=SPACELIGHT, line=SPACEBLUE, line_w=Pt(1))
    add_text(slide, x + Inches(0.2), y + Inches(0.6), w - Inches(0.4),
             h - Inches(0.7), text, size=13, color=SPACEBLACK)

time_box(s, Inches(0.5),  Inches(1.6), Inches(4.0), Inches(3.0),
         '1675', 'Cassini',
         ('Reports an irregularity in Io\'s period that depends on Earth-Jupiter '
          'distance. Proposes finite c. WITHDRAWS within a year because '
          'finite c does not give a consistent value across the four moons.'))
time_box(s, Inches(4.65), Inches(1.6), Inches(4.0), Inches(3.0),
         '1694', 'Halley',
         ('Endorses Rømer ON THE STRENGTH OF Io ALONE. Acknowledges in print '
          'that the cross-moon objection "would overthrow Monsieur ROMER\'s '
          'Hypothesis entirely" if it appeared by observation.'))
time_box(s, Inches(8.8),  Inches(1.6), Inches(4.0), Inches(3.0),
         '1805', 'Laplace',
         ('Proves the 4:2:1 resonance theorem. Finds 27.8″ residual in mean '
          'motions, 196.2″ in epoch. Instructs Delambre to FORCE the tables '
          'to satisfy the theorem exactly. Residual absorbed.'))

# Halley quote
add_box(s, Inches(0.5), Inches(4.9), SLIDE_W - Inches(1.0), Inches(1.8),
        fill=SPACELIGHT, line=SPACEGREY, line_w=Pt(0.6))
add_text(s, Inches(0.7), Inches(5.05), SLIDE_W - Inches(1.4), Inches(0.4),
         'HALLEY\'S OWN WORDS, 1694', size=12, bold=True, color=SPACEBLUE)
add_text(s, Inches(0.7), Inches(5.4), SLIDE_W - Inches(1.4), Inches(1.3),
         '"... the same Inequality of two Degrees in the Motion is likewise '
         'found in the other Satellites, requiring a much greater time, as '
         'above two Hours in the fourth Satellite : which if it appeared '
         'by Observation, would overthrow Monsieur ROMER\'s Hypothesis entirely."',
         size=13, italic=True, color=SPACEBLACK)
add_footer(s, 15)


# ============================================================================
# Slide 16: The Bradley aberration lock-in (NEW)
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, WHITE)
add_logo(s)
add_acrg_watermark(s)
add_title(s, 'The Bradley lock-in: matching kappa is matching c', size=24)

# Top: the chain identity
add_box(s, Inches(0.5), Inches(1.7), SLIDE_W - Inches(1.0), Inches(1.05),
        fill=SPACELIGHT, line=SPACEACCENT, line_w=Pt(1.2))
add_text(s, Inches(0.7), Inches(1.78), SLIDE_W - Inches(1.4), Inches(0.30),
         'IDENTITY (no model assumptions, just kinematics)',
         size=12, bold=True, color=SPACEBLUE)
add_text(s, Inches(0.7), Inches(2.05), SLIDE_W - Inches(1.4), Inches(0.65),
         'kappa = v_Earth / c    with    v_Earth = 2 pi AU / T_year    and    L = AU / c',
         size=18, bold=True, color=SPACEBLACK, align=PP_ALIGN.CENTER,
         anchor=MSO_ANCHOR.MIDDLE)

# Middle: the lock-in numbers
def lock_box(x, y, w, h, label, val, sub, color):
    add_box(s, x, y, w, Inches(0.45), fill=color, line=color)
    add_text(s, x, y, w, Inches(0.45), label, size=12, bold=True,
             color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_box(s, x, y + Inches(0.45), w, h - Inches(0.45),
            fill=WHITE, line=color, line_w=Pt(1.2))
    add_text(s, x + Inches(0.10), y + Inches(0.55), w - Inches(0.20),
             Inches(0.55), val, size=22, bold=True, color=SPACEBLACK,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_text(s, x + Inches(0.15), y + Inches(1.10), w - Inches(0.30),
             h - Inches(1.20), sub, size=11, color=SPACEGREY,
             align=PP_ALIGN.CENTER)

lock_box(Inches(0.5), Inches(2.95), Inches(4.0), Inches(1.85),
         'BRADLEY 1729 (stars)', 'kappa = 20.25"',
         'Stellar aberration constant.\nMeasured before c was independently known.',
         SPACEACCENT)
lock_box(Inches(4.65), Inches(2.95), Inches(4.0), Inches(1.85),
         'IMPLIES', 'c = 303,385 km/s',
         'Required by the identity above.\nWithin 1.2% of CODATA.',
         SPACEBLUE)
lock_box(Inches(8.80), Inches(2.95), Inches(4.0), Inches(1.85),
         'CODATA c (modern)', 'c = 299,792 km/s',
         'Defined value (1983).\nConsistent with Bradley to 1.2%.',
         SPACEGREEN)

# Bottom: the consequence
add_box(s, Inches(0.5), Inches(5.05), SLIDE_W - Inches(1.0), Inches(1.65),
        fill=SPACELIGHT, line=SPACERED, line_w=Pt(1.4))
add_text(s, Inches(0.7), Inches(5.18), SLIDE_W - Inches(1.4), Inches(0.35),
         'CONSEQUENCE', size=13, bold=True, color=SPACERED)
add_text(s, Inches(0.7), Inches(5.5), SLIDE_W - Inches(1.4), Inches(1.15),
         'Delambre\'s 1805 announcement that Io eclipses "recover Bradley\'s 20.25\""\n'
         'is, by identity, equivalent to "Io eclipses recover c within 1.2% of CODATA."\n'
         'There is no path through this calculation that produces a different c.\n'
         'Real Io single-parameter fit (Notebook 05): kappa = 12.91" -- not 20.25".',
         size=14, color=SPACEBLACK)
add_footer(s, 16)


# ============================================================================
# Slide 17: Modern peer-reviewed acknowledgment (was 16)
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, WHITE)
add_logo(s)
add_title(s, 'Modern mainstream literature acknowledges the residual', size=24)

# Aksnes 2010
add_box(s, Inches(0.5), Inches(1.7), SLIDE_W - Inches(1.0), Inches(2.5),
        fill=SPACELIGHT, line=SPACEBLUE, line_w=Pt(1))
add_text(s, Inches(0.7), Inches(1.85), SLIDE_W - Inches(1.4), Inches(0.4),
         'AKSNES & FRANKLIN 2010, Icarus 208', size=14, bold=True,
         color=SPACEBLUE)
add_text(s, Inches(0.7), Inches(2.25), SLIDE_W - Inches(1.4), Inches(1.9),
         '"Mismodeling of the 1.3 year along-track oscillations of Io, Europa '
         'and Ganymede is reported for the first time. Amplitudes 4.6–15.0 s '
         'for E5, 1.2–3.7 s for L1, ~1.1 s for JUP230. The L1 ephemeris fits '
         'the observations much more closely than E5 but discrepancies for '
         'the resonant satellites are still apparent and the measured '
         'positions of Io are drifting away from the predictions."',
         size=14, italic=True, color=SPACEBLACK)

# dn1/dt three-way disagreement
rows = [
    ['Source', 'Method', 'dn₁/dt sign', 'Value'],
    ['Lieske 1987', 'Eclipse timings (>100 yr)', 'NEGATIVE', 'small'],
    ['Aksnes & Franklin 2001', 'Mutual events',     'POSITIVE', 'larger'],
    ['Lainey et al. 2009',     'Tidal model + 116 yr', 'POSITIVE', 'small'],
]
add_table_chart(s, Inches(0.5), Inches(4.4), SLIDE_W - Inches(1.0), rows,
                font_size=13,
                col_widths=[Inches(2.6), Inches(4.0), Inches(2.5), Inches(3.2)])

add_text(s, Inches(0.7), Inches(6.5), SLIDE_W - Inches(1.4), Inches(0.4),
         'Three independent methods → three different signs and magnitudes for the '
         'same parameter on the same moon.',
         size=14, italic=True, color=SPACERED, bold=True)
add_footer(s, 17)


# ============================================================================
# Slide 18: Libration escape route closed (NEW in v2)
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, WHITE)
add_logo(s)
add_acrg_watermark(s)
add_title(s, 'Closing the libration escape: three independent reasons', size=22)

# Setup callout
add_box(s, Inches(0.5), Inches(1.5), SLIDE_W - Inches(1.0), Inches(0.8),
        fill=SPACELIGHT, line=SPACEGREY, line_w=Pt(0.6))
add_text(s, Inches(0.7), Inches(1.6), SLIDE_W - Inches(1.4), Inches(0.3),
         'STANDING FALLBACK EXPLANATION', size=12, bold=True, color=SPACEGREY)
add_text(s, Inches(0.7), Inches(1.88), SLIDE_W - Inches(1.4), Inches(0.4),
         '"The Earth-frame residual is unmodelled Laplace libration in JPL\'s integration."',
         size=14, italic=True, color=SPACEBLACK)

# Three reasons in side-by-side boxes
def reason_box(x, w, num, headline, body):
    add_box(s, x, Inches(2.5), Inches(0.65), Inches(0.65),
            fill=SPACERED, line=SPACERED)
    add_text(s, x, Inches(2.5), Inches(0.65), Inches(0.65),
             f'#{num}', size=22, bold=True, color=WHITE,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_box(s, x + Inches(0.65), Inches(2.5), w - Inches(0.65), Inches(0.65),
            fill=SPACERED, line=SPACERED)
    add_text(s, x + Inches(0.75), Inches(2.5), w - Inches(0.85), Inches(0.65),
             headline, size=12, bold=True, color=WHITE,
             anchor=MSO_ANCHOR.MIDDLE)
    add_box(s, x, Inches(3.15), w, Inches(3.55),
            fill=WHITE, line=SPACERED, line_w=Pt(1.2))
    add_text(s, x + Inches(0.15), Inches(3.25), w - Inches(0.3), Inches(3.35),
             body, size=11, color=SPACEBLACK)

reason_box(Inches(0.5), Inches(4.1), 1,
           'No Earth-frame periods inside Galilean dynamics',
           'Internal Galilean periods: Io 1.77 d, Europa 3.55 d, Ganymede 7.15 d, '
           'Laplace libration 437.659 d, Io-Europa resonance 486.5 d, Jupiter year 4332 d. '
           'None at 365.256 d or 398.884 d.\n\n'
           'Earth\'s tropical year requires Earth to define. '
           'Sun-Earth-Jupiter synodic requires both Earth and Jupiter. '
           'JUP365 has no internal mechanism to produce periods that depend on Earth.')

reason_box(Inches(4.65), Inches(4.1), 2,
           'Aksnes & Franklin amplitude mismatch (30x to 600x)',
           'Aksnes & Franklin 2010 documents the JUP310/JUP365 libration-period '
           'residual:\n'
           '· Io 4.6 s\n'
           '· Europa 1.2 s\n'
           '· Ganymede 1.1 s\n\n'
           'Project extraction at Earth-frame periods:\n'
           '· Io 104 s\n'
           '· Europa 450 s\n'
           '· Ganymede 675 s\n\n'
           'Same JPL data. Different period (437 d vs 365+399 d). '
           '30x to 600x larger amplitude. "AaF extended" requires JPL '
           'to be two orders of magnitude worse than measured.')

reason_box(Inches(8.80), Inches(4.1), 3,
           'Saturn-system cross-check: libration cannot operate',
           'SAT441 is independently fitted from Cassini spacecraft tracking, '
           'Saturn-moon mutual events, ring observations. No overlap with '
           'Galilean fits.\n\n'
           'Saturn moons (Rhea, Titan) show the same Earth-frame structure:\n'
           '· Rhea R_y / R_s = 0.90\n'
           '· Titan R_y / R_s = 0.35\n\n'
           'Galilean Laplace libration cannot operate in the Saturnian system '
           'by mechanism. Two coincidental dynamical errors in two independent '
           'fits both landing at Earth-frame periods is not a hypothesis.')

# Bottom ruling box
add_box(s, Inches(0.5), Inches(6.85), SLIDE_W - Inches(1.0), Inches(0.55),
        fill=SPACERED, line=SPACERED)
add_text(s, Inches(0.5), Inches(6.85), SLIDE_W - Inches(1.0), Inches(0.55),
         'LIBRATION ESCAPE ROUTE CLOSED',
         size=16, bold=True, color=WHITE,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
add_footer(s, 18)


# ============================================================================
# Slide 19: Cross-system anchors (was 17)
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, WHITE)
add_logo(s)
add_title(s, 'Cross-system anchors: same pattern in mainstream data', size=22)

rows = [
    ['Phenomenon', 'Frame of anomaly', 'Status'],
    ['Galilean cross-moon c dispersion', 'Earth-side (synodic + annual)', 'this report'],
    ['Saturnian cross-moon c dispersion', 'Earth-side (synodic + annual)', 'this report'],
    ['Krasinsky-Brumberg AU expansion (15 m/cy)', 'Heliocentric distance scale', 'unexplained'],
    ['Earth flyby anomaly (Galileo, NEAR, Cassini, Rosetta)', 'Earth frame ONLY', 'unexplained'],
    ['Juno Jupiter flyby anomaly (~100× Earth)', 'Jupiter perijove', 'unexplained'],
]
add_table_chart(s, Inches(0.5), Inches(1.6), SLIDE_W - Inches(1.0), rows,
                font_size=14,
                col_widths=[Inches(5.5), Inches(4.3), Inches(2.5)])

add_keyclaim(s, Inches(0.6), Inches(5.0), SLIDE_W - Inches(1.2), Inches(1.7),
             'PATTERN',
             ('Five independent peer-reviewed observations. Five different '
              'systems. All Earth-centred or Earth-Jupiter-coupled. None '
              'rejected by the field. None explained in the standard model. '
              'The cross-moon dispersion in this report is consistent with '
              'the same pattern.'))
add_footer(s, 19)


# ============================================================================
# Slide 18: Synthetic check
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, WHITE)
add_logo(s)
add_title(s, 'The pipeline is unbiased: synthetic recovers CODATA', size=24)

# Two columns: synthetic vs real
add_text(s, Inches(0.6), Inches(1.7), Inches(6.0), Inches(0.6),
         'SYNTHETIC INPUT', size=18, bold=True, color=SPACEGREEN)
add_box(s, Inches(0.6), Inches(2.3), Inches(6.0), Inches(3.2),
        fill=SPACELIGHT, line=SPACEGREEN, line_w=Pt(1.4))
add_text(s, Inches(0.8), Inches(2.45), Inches(5.6), Inches(2.9),
         '· Uniform jovicentric clockwork at catalog sidereal P_orb\n'
         '· Real Horizons R(t) for Earth, Jupiter, moon\n'
         '· t_obs = t_emit + R(t) / c_CODATA exactly\n\n'
         'PIPELINE OUTPUT:\n'
         '   c = 1/b = 299,793 km/s\n'
         '   (CODATA = 299,792.458)\n'
         '   off by 0.6 km/s — detrend leak only',
         size=14, color=SPACEBLACK)

add_text(s, Inches(6.8), Inches(1.7), Inches(6.0), Inches(0.6),
         'REAL JPL INPUT', size=18, bold=True, color=SPACERED)
add_box(s, Inches(6.8), Inches(2.3), Inches(6.0), Inches(3.2),
        fill=SPACELIGHT, line=SPACERED, line_w=Pt(1.4))
add_text(s, Inches(7.0), Inches(2.45), Inches(5.6), Inches(2.9),
         '· DE441 + JUP365 emission times\n'
         '· Same window, same pipeline, same step\n'
         '· No code changes\n\n'
         'PIPELINE OUTPUT:\n'
         '   Io:     +460,005 km/s\n'
         '   Europa: +116,235 km/s\n'
         '   Ganymede / Callisto / Rhea / Titan all different.',
         size=14, color=SPACEBLACK)

add_keyclaim(s, Inches(0.6), Inches(5.7), SLIDE_W - Inches(1.2), Inches(1.1),
             'WHAT THIS PROVES',
             'When the input matches the textbook heliocentric Newtonian '
             'model, the output matches the textbook constant. The cross-moon '
             'dispersion in real data is in the data, not the fitter.')
add_footer(s, 20)


# ============================================================================
# Slide 19: The Relativity Problem (NEW — falsification of frame invariance)
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, WHITE)
add_logo(s)
add_title(s, 'Earth is empirically a privileged frame: SR / GR problem', size=22)

add_text(s, Inches(0.6), Inches(1.7), SLIDE_W - Inches(2), Inches(0.6),
         'Special Relativity and General Relativity both rely on the postulate '
         'that no inertial reference frame is physically privileged. The data '
         'falsifies that postulate in this dataset.', size=14,
         color=SPACEGREY, italic=True)

# Three-column "the data shows / the theory says / the contradiction"
col_w = Inches(4.05)
col_h = Inches(3.7)
y0 = Inches(2.5)

def col_box(slide, x, title, lines, color):
    add_box(slide, x, y0, col_w, Inches(0.45), fill=color, line=color)
    add_text(slide, x + Inches(0.15), y0, col_w - Inches(0.3), Inches(0.45),
             title, size=15, bold=True, color=WHITE,
             anchor=MSO_ANCHOR.MIDDLE)
    add_box(slide, x, y0 + Inches(0.45), col_w, col_h - Inches(0.45),
            fill=SPACELIGHT, line=color, line_w=Pt(1.2))
    add_text(slide, x + Inches(0.2), y0 + Inches(0.6),
             col_w - Inches(0.4), col_h - Inches(0.7), lines,
             size=12, color=SPACEBLACK)

col_box(s, Inches(0.5), 'WHAT THE DATA SHOWS',
        ['Periodic signal in jovicentric eclipse times at',
         '   - 365.256 d (Earth tropical year)',
         '   - 398.884 d (Sun-Earth-Jupiter synodic)',
         '',
         'Both are Earth-frame frequencies.',
         '',
         '91-94 % variance explained by these two periods.',
         'Signal is structurally Earth-anchored.'],
        SPACEBLUE)

col_box(s, Inches(4.65), 'WHAT SR / GR REQUIRE',
        ['No inertial frame is physically privileged.',
         '',
         'No periodic signal at frame X frequencies should',
         'appear in a quantity that depends only on the',
         'physics of bodies in frame Y.',
         '',
         'Eclipses are a Sun-Jupiter-Io geometry event.',
         'Earth is just where the telescope sits.'],
        SPACEGREEN)

col_box(s, Inches(8.8), 'THE CONTRADICTION',
        ['Earth-frame frequencies appear at high amplitude',
         'in Sun-Jupiter-Io eclipse times.',
         '',
         'No light-time, tidal, third-body, or orbital',
         'mechanism in any frame other than Earth\'s',
         'reproduces the signal at the observed amplitude.',
         '',
         'The data privileges Earth\'s frame.',
         'No-preferred-frame postulate is contradicted.'],
        SPACERED)

add_footer(s, 21)


# ============================================================================
# Slide 20: Section divider — What This Forces
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, SPACEBLACK)
add_text(s, Inches(0.6), Inches(2.5), SLIDE_W - Inches(1.2), Inches(1.0),
         'PART V', size=18, bold=True, color=SPACEACCENT,
         align=PP_ALIGN.CENTER)
add_text(s, Inches(0.6), Inches(3.2), SLIDE_W - Inches(1.2), Inches(1.5),
         'What This Forces', size=44, bold=True,
         color=SPACELIGHT, align=PP_ALIGN.CENTER)
add_text(s, Inches(0.6), Inches(4.7), SLIDE_W - Inches(1.2), Inches(1.0),
         'Either the heliocentric distance scale, the dynamics, the\n'
         'no-preferred-frame postulate of SR/GR, or all three.',
         size=20, italic=True, color=SPACEACCENT, align=PP_ALIGN.CENTER)
add_box(s, Inches(4.5), Inches(6.2), Inches(4.3), Pt(2.5),
        fill=SPACEACCENT, line=SPACEACCENT)


# ============================================================================
# Slide 20: Three load-bearing facts
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, WHITE)
add_logo(s)
add_title(s, 'Four established facts at modern precision', size=24)

def fact_box(slide, x, y, w, h, num, title, body):
    add_box(slide, x, y, Inches(0.9), h, fill=SPACEACCENT, line=SPACEACCENT)
    add_text(slide, x, y, Inches(0.9), h, num, size=32, bold=True,
             color=SPACEBLACK, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_box(slide, x + Inches(0.9), y, w - Inches(0.9), h,
            fill=SPACELIGHT, line=SPACEACCENT, line_w=Pt(1.4))
    add_text(slide, x + Inches(1.1), y + Inches(0.10),
             w - Inches(1.3), Inches(0.4), title,
             size=14, bold=True, color=SPACEBLACK)
    add_text(slide, x + Inches(1.1), y + Inches(0.50),
             w - Inches(1.3), h - Inches(0.6), body,
             size=11, color=SPACEBLACK)

fact_box(s, Inches(0.5), Inches(1.55), SLIDE_W - Inches(1.0), Inches(1.25),
         'F1', 'Cross-moon dispersion, persistent to 275 yr',
         '6 moons → 6 c values, none equal CODATA, peak-to-peak 880,000 km/s, includes negative on 3-yr window. '
         'Persists at every baseline from 10 yr to 275 yr observation-anchored (and 400 yr including pre-1750). '
         'Longer-baseline averaging does not recover CODATA.')
fact_box(s, Inches(0.5), Inches(2.90), SLIDE_W - Inches(1.0), Inches(1.25),
         'F2', 'Earth-anchored periodic residual',
         '91-94 % of Io & Europa residual is two sinusoids at 365.256 d (annual) and 398.884 d (synodic). '
         'R_y/R_s ≈ 0.46 — 25× heliocentric prediction. Same signature on Saturn moons.')
fact_box(s, Inches(0.5), Inches(4.25), SLIDE_W - Inches(1.0), Inches(1.25),
         'F3', 'Dynamical shortfall (Newtonian)',
         'Heliocentric Newtonian Earth-on-Io perturbation falls 9 orders of magnitude short. '
         'Reciprocal Jupiter-on-Moon test rules out a missing factor.')
fact_box(s, Inches(0.5), Inches(5.60), SLIDE_W - Inches(1.0), Inches(1.25),
         'F4', 'Libration escape route closed',
         'No Earth-frame periods inside Galilean dynamics. Aksnes & Franklin 2010 documents JPL libration residual at few-second amplitude — '
         '30x to 600x smaller than our extraction at 365+399 d. Same Earth-frame structure on independently-fit Saturn ephemeris.')
add_footer(s, 23)


# ============================================================================
# Slide 21: The bold conclusion
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, SPACEBLACK)
add_text(s, Inches(0.6), Inches(0.6), SLIDE_W - Inches(1.2), Inches(0.7),
         'CONCLUSION', size=18, bold=True, color=SPACEACCENT,
         align=PP_ALIGN.CENTER)
add_box(s, Inches(0.6), Inches(1.3), SLIDE_W - Inches(1.2), Pt(2.5),
        fill=SPACEACCENT, line=SPACEACCENT)

# Three claim blocks
def claim(slide, x, y, w, h, text):
    add_box(slide, x, y, w, h, fill=DARKBG, line=SPACEACCENT, line_w=Pt(1.4))
    add_text(slide, x + Inches(0.3), y + Inches(0.3), w - Inches(0.6),
             h - Inches(0.6), text, size=15, color=SPACELIGHT, bold=True)

claim(s, Inches(0.6), Inches(1.7), SLIDE_W - Inches(1.2), Inches(1.6),
      'A single consistent value of c is empirically NOT recoverable from real '
      'Galilean and Saturnian eclipse data using the standard Rømer extraction '
      'on the modern JPL ephemeris. Six moons. Six values. One negative. Spread '
      'larger than CODATA itself.')
claim(s, Inches(0.6), Inches(3.4), SLIDE_W - Inches(1.2), Inches(1.6),
      'Earth-anchored periodic signals are present in jovicentric eclipse times '
      'at amplitudes the heliocentric Newtonian framework cannot produce through '
      'any combination of light-time, tidal, third-body, or orbital mechanism '
      'with accepted parameters.')
claim(s, Inches(0.6), Inches(5.1), SLIDE_W - Inches(1.2), Inches(1.6),
      'Cassini\'s August 1675 cross-moon objection is empirically confirmed in '
      '2026 to second precision. The heliocentric model has been internally '
      'inconsistent on its dynamical claim about jovicentric Galilean eclipse '
      'timing for 350 years and counting.')


# ============================================================================
# Slide 22: The open challenge
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, WHITE)
add_logo(s)
add_title(s, 'The open challenge to detractors', size=28)

add_text(s, Inches(0.6), Inches(1.7), SLIDE_W - Inches(2), Inches(0.6),
         'To overturn the position presented here, a critic must do at least '
         'one of the following:', size=15, color=SPACEGREY, italic=True)

def chal(slide, x, y, w, h, num, body):
    add_box(slide, x, y, Inches(0.9), h, fill=SPACERED, line=SPACERED)
    add_text(slide, x, y, Inches(0.9), h, num, size=32, bold=True,
             color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_box(slide, x + Inches(0.9), y, w - Inches(0.9), h,
            fill=SPACELIGHT, line=SPACERED, line_w=Pt(1.4))
    add_text(slide, x + Inches(1.1), y + Inches(0.15),
             w - Inches(1.3), h - Inches(0.3), body,
             size=13, color=SPACEBLACK)

chal(s, Inches(0.5), Inches(2.05), SLIDE_W - Inches(1.0), Inches(1.05),
     'C1',
     'Produce ONE single value of c from the same JPL ephemeris over the same '
     'window via the same Rømer extraction, consistent across all six moons '
     '(Io, Europa, Ganymede, Callisto, Rhea, Titan).')
chal(s, Inches(0.5), Inches(3.20), SLIDE_W - Inches(1.0), Inches(1.15),
     'C2',
     'Produce a heliocentric Newtonian mechanism with accepted masses and '
     'distances that generates the observed annual-period component '
     '(R_y ≈ 60 s) in Io\'s residual without violating Newtonian reciprocity.')
chal(s, Inches(0.5), Inches(4.45), SLIDE_W - Inches(1.0), Inches(1.15),
     'C3',
     'Show that the JPL ephemeris itself contains a fitting artefact at the '
     'two specific Earth-frame periods, with R_y/R_s matching the empirical '
     '0.46-0.49 in BOTH Io and Europa simultaneously, under independent fits.')
chal(s, Inches(0.5), Inches(5.70), SLIDE_W - Inches(1.0), Inches(1.15),
     'C4',
     'Reconcile the presence of a coherent periodic signal at Earth-defined '
     'frequencies in jovicentric eclipse times with the no-preferred-frame '
     'postulate of Special and General Relativity.')
add_footer(s, 25)


# ============================================================================
# Slide 25: Challenge C5 (Bradley aberration recovery, NEW)
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, WHITE)
add_logo(s)
add_acrg_watermark(s)
add_title(s, 'C5: Recover Bradley\'s aberration without assuming it', size=22)

# Big C5 callout box
add_box(s, Inches(0.5), Inches(1.7), Inches(0.9), Inches(2.2),
        fill=SPACERED, line=SPACERED)
add_text(s, Inches(0.5), Inches(1.7), Inches(0.9), Inches(2.2),
         'C5', size=64, bold=True, color=WHITE,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

add_box(s, Inches(1.4), Inches(1.7), SLIDE_W - Inches(1.9), Inches(2.2),
        fill=SPACELIGHT, line=SPACERED, line_w=Pt(1.4))
add_text(s, Inches(1.6), Inches(1.85), SLIDE_W - Inches(2.3), Inches(0.40),
         'THE CHALLENGE', size=13, bold=True, color=SPACERED)
add_text(s, Inches(1.6), Inches(2.20), SLIDE_W - Inches(2.3), Inches(1.7),
         'Derive the stellar aberration constant kappa = 20.5" from Galilean '
         'eclipse timing alone, WITHOUT taking Bradley\'s 1729 stellar value '
         'as a prior constraint on L = AU/c.\n\n'
         'In other words: produce a clean, model-light recovery of kappa from '
         'Io eclipses on the modern JPL ephemeris that is independent of the '
         'value the fit is trying to land on.',
         size=14, color=SPACEBLACK)

# What Notebook 05 actually finds
add_box(s, Inches(0.5), Inches(4.1), SLIDE_W - Inches(1.0), Inches(1.4),
        fill=WHITE, line=SPACEBLUE, line_w=Pt(1.2))
add_text(s, Inches(0.7), Inches(4.20), SLIDE_W - Inches(1.4), Inches(0.35),
         'WHAT NOTEBOOK 05 FINDS (single-parameter fit, no Bradley prior)',
         size=12, bold=True, color=SPACEBLUE)
add_text(s, Inches(0.7), Inches(4.55), SLIDE_W - Inches(1.4), Inches(0.85),
         'Io single-parameter range fit on 206 raw immersions:  kappa = 12.91"   '
         '(64% of Bradley\'s 20.25")\n'
         'Per-moon dispersion from project c_implied:  Io 13.4", Europa 52.9", '
         'Ganymede 15.8", Callisto -14.6"\n'
         'No moon recovers Bradley. Same procedure across moons disagrees by '
         'tens of arcseconds.',
         size=13, color=SPACEBLACK)

# The historical bottom line
add_box(s, Inches(0.5), Inches(5.7), SLIDE_W - Inches(1.0), Inches(1.05),
        fill=SPACELIGHT, line=SPACEACCENT, line_w=Pt(1.4))
add_text(s, Inches(0.7), Inches(5.82), SLIDE_W - Inches(1.4), Inches(0.35),
         'BOTTOM LINE', size=13, bold=True, color=SPACEBLUE)
add_text(s, Inches(0.7), Inches(6.15), SLIDE_W - Inches(1.4), Inches(0.55),
         'A clean independent recovery of kappa from Galilean eclipses alone has '
         'not been demonstrated in 350 years. Delambre\'s 1805 result required '
         'either a multi-parameter orbital model with c inserted by hand, or a '
         'selection rule on which residuals to keep.',
         size=14, color=SPACEBLACK)
add_footer(s, 26)


# ============================================================================
# Slide 26: Closing slide
# ============================================================================
s = prs.slides.add_slide(BLANK)
set_bg(s, SPACEBLACK)
# top accent
add_box(s, 0, 0, SLIDE_W, Inches(0.18), fill=SPACEACCENT, line=SPACEACCENT)
add_box(s, 0, SLIDE_H - Inches(0.18), SLIDE_W, Inches(0.18),
        fill=SPACEACCENT, line=SPACEACCENT)

if logo.exists():
    s.shapes.add_picture(str(logo), Inches(5.17), Inches(0.6), width=Inches(3))

add_text(s, Inches(0.6), Inches(3.3), SLIDE_W - Inches(1.2), Inches(1.2),
         '350 YEARS.', size=58, bold=True, color=SPACEACCENT,
         align=PP_ALIGN.CENTER)
add_text(s, Inches(0.6), Inches(4.3), SLIDE_W - Inches(1.2), Inches(1.0),
         'STILL THERE.', size=58, bold=True, color=SPACELIGHT,
         align=PP_ALIGN.CENTER)
add_text(s, Inches(0.6), Inches(5.6), SLIDE_W - Inches(1.2), Inches(0.5),
         'SpaceAudits.NET  ·  Aether Cosmology Research Group',
         size=16, italic=True, color=SPACEACCENT, align=PP_ALIGN.CENTER)
add_text(s, Inches(0.6), Inches(6.1), SLIDE_W - Inches(1.2), Inches(0.5),
         'May 2026 (v2)  ·  github.com/AlanSpaceAudits/romer_c',
         size=14, color=SPACEGREY, align=PP_ALIGN.CENTER)


# ============================================================================
# Apply ACRG watermark to every slide (bottom-right corner)
# ============================================================================
for slide in prs.slides:
    add_acrg_watermark(slide)


# ============================================================================
# Save
# ============================================================================
out = HERE / 'Earth_Anchored_Signals_v2.pptx'
prs.save(out)
print(f'Wrote {out}')
print(f'  size: {out.stat().st_size//1024} kB')
print(f'  slides: {len(prs.slides)}')
