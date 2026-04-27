import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Rectangle

fig, ax = plt.subplots(figsize=(16, 11))
ax.set_xlim(0, 16)
ax.set_ylim(0, 11)
ax.axis('off')
ax.set_facecolor('#f7f5ee')
fig.patch.set_facecolor('#f7f5ee')

# Title
ax.text(8, 10.55, 'Skumppa-robotti: Arduino Uno + 4x HX711 + 4x Load Cell',
        ha='center', fontsize=15, fontweight='bold', color='#222')
ax.text(8, 10.18, 'kytkentakaavio', ha='center', fontsize=11, color='#555', style='italic')

# ---------- Arduino Uno ----------
arduino_x, arduino_y, arduino_w, arduino_h = 1.0, 3.5, 3.2, 5.5
ax.add_patch(FancyBboxPatch((arduino_x, arduino_y), arduino_w, arduino_h,
                            boxstyle="round,pad=0.05", linewidth=2,
                            edgecolor='#1a4f8a', facecolor='#2d7dd2'))
ax.text(arduino_x + arduino_w/2, arduino_y + arduino_h - 0.3, 'ARDUINO UNO',
        ha='center', fontsize=11, fontweight='bold', color='white')

# Arduino pins (right side)
arduino_pins = [
    ('5V',  arduino_y + 5.0, '#d62828'),
    ('GND', arduino_y + 4.6, '#222'),
    ('D2',  arduino_y + 4.0, '#e8a33d'),
    ('D3',  arduino_y + 3.6, '#3a9d3a'),
    ('D4',  arduino_y + 3.0, '#e8a33d'),
    ('D5',  arduino_y + 2.6, '#3a9d3a'),
    ('D6',  arduino_y + 2.0, '#e8a33d'),
    ('D7',  arduino_y + 1.6, '#3a9d3a'),
    ('D8',  arduino_y + 1.0, '#e8a33d'),
    ('D9',  arduino_y + 0.6, '#3a9d3a'),
]
pin_x = arduino_x + arduino_w
for name, y, color in arduino_pins:
    ax.add_patch(Rectangle((pin_x - 0.15, y - 0.08), 0.3, 0.16,
                           facecolor='#444', edgecolor='black'))
    ax.text(pin_x - 0.5, y, name, ha='right', va='center', fontsize=8.5,
            fontweight='bold', color='white')

# USB to PC text
ax.add_patch(Rectangle((arduino_x - 0.3, arduino_y + arduino_h - 1.2), 0.3, 0.5,
                       facecolor='#888', edgecolor='black'))
ax.annotate('USB ->\ntietokoneelle', xy=(arduino_x - 0.3, arduino_y + arduino_h - 0.95),
            xytext=(arduino_x - 1.0, arduino_y + arduino_h - 0.5),
            fontsize=8, ha='center',
            arrowprops=dict(arrowstyle='->', color='#444', lw=1))

# ---------- HX711 modules ----------
hx_x = 7.0
hx_w, hx_h = 2.4, 1.4
hx_positions = []  # store y for each
hx_y_top = 8.4
hx_gap = 1.7

cell_pins = ['D2/D3', 'D4/D5', 'D6/D7', 'D8/D9']
for i in range(4):
    y = hx_y_top - i * hx_gap
    hx_positions.append(y)
    ax.add_patch(FancyBboxPatch((hx_x, y), hx_w, hx_h,
                                boxstyle="round,pad=0.03", linewidth=1.5,
                                edgecolor='#5a3a1a', facecolor='#c9302c'))
    ax.text(hx_x + hx_w/2, y + hx_h - 0.25, f'HX711 #{i+1}',
            ha='center', fontsize=10, fontweight='bold', color='white')
    ax.text(hx_x + hx_w/2, y + hx_h - 0.55, '24-bit ADC',
            ha='center', fontsize=7, color='white', style='italic')

    # Left side pins (Arduino side)
    left_pins = [('VCC', y + 1.0, '#d62828'),
                 ('GND', y + 0.75, '#222'),
                 ('DT',  y + 0.5,  '#e8a33d'),
                 ('SCK', y + 0.25, '#3a9d3a')]
    for name, py, color in left_pins:
        ax.add_patch(Rectangle((hx_x - 0.05, py - 0.04), 0.1, 0.08,
                               facecolor='#ffd700', edgecolor='black'))
        ax.text(hx_x + 0.15, py, name, ha='left', va='center', fontsize=7,
                fontweight='bold', color='white')

    # Right side pins (load cell side)
    right_pins = [('E+', y + 1.0, '#d62828'),
                  ('E-', y + 0.75, '#222'),
                  ('A+', y + 0.5,  '#3a9d3a'),
                  ('A-', y + 0.25, '#ffffff')]
    for name, py, color in right_pins:
        ax.add_patch(Rectangle((hx_x + hx_w - 0.05, py - 0.04), 0.1, 0.08,
                               facecolor='#ffd700', edgecolor='black'))
        ax.text(hx_x + hx_w - 0.15, py, name, ha='right', va='center', fontsize=7,
                fontweight='bold', color='white')

# ---------- Load cells ----------
lc_x = 12.5
lc_w, lc_h = 2.6, 1.0
for i in range(4):
    y = hx_positions[i] + 0.2
    # Bar (load cell shape)
    ax.add_patch(FancyBboxPatch((lc_x, y), lc_w, lc_h,
                                boxstyle="round,pad=0.02", linewidth=1.5,
                                edgecolor='#444', facecolor='#9a9a9a'))
    # "Hole" on bar to make it look like a load cell
    ax.add_patch(patches.Circle((lc_x + 0.4, y + lc_h/2), 0.15,
                                facecolor='#222', edgecolor='black'))
    ax.add_patch(patches.Circle((lc_x + lc_w - 0.4, y + lc_h/2), 0.15,
                                facecolor='#222', edgecolor='black'))
    ax.text(lc_x + lc_w/2, y + lc_h/2 + 0.05, f'LOAD CELL #{i+1}',
            ha='center', fontsize=9, fontweight='bold', color='white')
    ax.text(lc_x + lc_w/2, y + lc_h/2 - 0.2, 'skumppalasi tahan',
            ha='center', fontsize=6.5, color='white', style='italic')

# ---------- Wires: Arduino -> HX711 ----------
# Power and ground bus
def draw_wire(x1, y1, x2, y2, color, lw=1.6, label=None, label_pos=None, label_color=None):
    ax.plot([x1, x2], [y1, y2], color=color, lw=lw, solid_capstyle='round', zorder=1)
    if label:
        lx, ly = label_pos
        ax.text(lx, ly, label, fontsize=7, color=label_color or color,
                fontweight='bold', ha='center',
                bbox=dict(boxstyle='round,pad=0.15', facecolor='#f7f5ee', edgecolor='none'))

# Arduino 5V and GND go to a vertical bus, then to each HX711
bus_5v_x = 5.5
bus_gnd_x = 5.8

# 5V bus
ax.plot([arduino_x + arduino_w + 0.15, bus_5v_x], [arduino_y + 5.0, arduino_y + 5.0],
        color='#d62828', lw=1.8)
ax.plot([bus_5v_x, bus_5v_x], [arduino_y + 5.0, hx_positions[3] + 1.0],
        color='#d62828', lw=1.8)

# GND bus
ax.plot([arduino_x + arduino_w + 0.15, bus_gnd_x], [arduino_y + 4.6, arduino_y + 4.6],
        color='#222', lw=1.8)
ax.plot([bus_gnd_x, bus_gnd_x], [arduino_y + 4.6, hx_positions[3] + 0.75],
        color='#222', lw=1.8)

# Each HX711 connections
dt_pins_y = [arduino_y + 4.0, arduino_y + 3.0, arduino_y + 2.0, arduino_y + 1.0]
sck_pins_y = [arduino_y + 3.6, arduino_y + 2.6, arduino_y + 1.6, arduino_y + 0.6]
dt_names = ['D2', 'D4', 'D6', 'D8']
sck_names = ['D3', 'D5', 'D7', 'D9']

for i in range(4):
    hy = hx_positions[i]
    # 5V branch
    ax.plot([bus_5v_x, hx_x], [hy + 1.0, hy + 1.0], color='#d62828', lw=1.8)
    # GND branch
    ax.plot([bus_gnd_x, hx_x], [hy + 0.75, hy + 0.75], color='#222', lw=1.8)
    # DT wire (orange/yellow)
    x_off = 4.7 + i * 0.15  # stagger
    ax.plot([arduino_x + arduino_w + 0.15, x_off, x_off, hx_x],
            [dt_pins_y[i], dt_pins_y[i], hy + 0.5, hy + 0.5],
            color='#e8a33d', lw=1.8)
    ax.text((arduino_x + arduino_w + 0.15 + x_off)/2, dt_pins_y[i] + 0.15,
            f'{dt_names[i]} -> DT', fontsize=7, color='#a86810',
            fontweight='bold')
    # SCK wire (green)
    x_off2 = 4.95 + i * 0.15
    ax.plot([arduino_x + arduino_w + 0.15, x_off2, x_off2, hx_x],
            [sck_pins_y[i], sck_pins_y[i], hy + 0.25, hy + 0.25],
            color='#3a9d3a', lw=1.8)
    ax.text((arduino_x + arduino_w + 0.15 + x_off2)/2, sck_pins_y[i] - 0.2,
            f'{sck_names[i]} -> SCK', fontsize=7, color='#1f5e1f',
            fontweight='bold')

# ---------- Wires: HX711 -> Load cell ----------
for i in range(4):
    hy = hx_positions[i]
    ly = hy + 0.2 + lc_h/2
    # E+ red
    ax.plot([hx_x + hx_w + 0.05, lc_x], [hy + 1.0, ly + 0.3], color='#d62828', lw=1.6)
    # E- black
    ax.plot([hx_x + hx_w + 0.05, lc_x], [hy + 0.75, ly + 0.1], color='#222', lw=1.6)
    # A+ green
    ax.plot([hx_x + hx_w + 0.05, lc_x], [hy + 0.5, ly - 0.1], color='#3a9d3a', lw=1.6)
    # A- white
    ax.plot([hx_x + hx_w + 0.05, lc_x], [hy + 0.25, ly - 0.3], color='#dddddd', lw=1.6)

# ---------- Legend ----------
legend_x = 0.5
legend_y = 2.7
ax.add_patch(FancyBboxPatch((legend_x, 0.3), 5.5, 2.3,
                            boxstyle="round,pad=0.05", linewidth=1.2,
                            edgecolor='#888', facecolor='#fffaf0'))
ax.text(legend_x + 0.2, 2.3, 'Johdotus / varikoodit', fontsize=10, fontweight='bold')

legend_items = [
    ('#d62828', 'Punainen', 'VCC / E+ (jannite)'),
    ('#222',    'Musta',    'GND / E- (maa)'),
    ('#e8a33d', 'Keltainen', 'DT - data (HX711 -> Arduino)'),
    ('#3a9d3a', 'Vihrea',   'SCK / A+ (kello / signaali)'),
    ('#dddddd', 'Valkoinen', 'A- (load cell signaali)'),
]
for i, (color, name, desc) in enumerate(legend_items):
    yy = 1.95 - i * 0.32
    ax.plot([legend_x + 0.3, legend_x + 0.9], [yy, yy], color=color, lw=3)
    ax.text(legend_x + 1.1, yy, f'{name}: {desc}', fontsize=8.5, va='center')

# ---------- Pin mapping table ----------
table_x = 6.5
ax.add_patch(FancyBboxPatch((table_x, 0.3), 8.7, 2.3,
                            boxstyle="round,pad=0.05", linewidth=1.2,
                            edgecolor='#888', facecolor='#fffaf0'))
ax.text(table_x + 0.2, 2.3, 'Pinnijako', fontsize=10, fontweight='bold')

headers = ['HX711', 'VCC', 'GND', 'DT', 'SCK', 'Load cell']
col_x = [table_x + 0.3, table_x + 1.5, table_x + 2.5, table_x + 3.5, table_x + 4.5, table_x + 5.7]
for cx, h in zip(col_x, headers):
    ax.text(cx, 1.95, h, fontsize=8.5, fontweight='bold', color='#333')

rows = [
    ['#1', '5V', 'GND', 'D2', 'D3', 'cell #1 (E+,E-,A+,A-)'],
    ['#2', '5V', 'GND', 'D4', 'D5', 'cell #2 (E+,E-,A+,A-)'],
    ['#3', '5V', 'GND', 'D6', 'D7', 'cell #3 (E+,E-,A+,A-)'],
    ['#4', '5V', 'GND', 'D8', 'D9', 'cell #4 (E+,E-,A+,A-)'],
]
for ri, row in enumerate(rows):
    yy = 1.6 - ri * 0.3
    for cx, val in zip(col_x, row):
        ax.text(cx, yy, val, fontsize=8, color='#222')

# Note
ax.text(8, 0.05,
        'HUOM: Load cellin johtojen varit voivat vaihdella valmistajan mukaan. Tarkista datalehti.',
        ha='center', fontsize=8, style='italic', color='#666')

plt.tight_layout()
plt.savefig('/sessions/trusting-wonderful-rubin/mnt/outputs/skumppa_wiring.png',
            dpi=180, bbox_inches='tight', facecolor='#f7f5ee')
print('OK')
