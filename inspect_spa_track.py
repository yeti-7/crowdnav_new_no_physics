import os
import glob
import re
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import track_config as tc

def get_next_sequence_filename(base_name="spa_track_layout", ext="png"):
    existing_files = glob.glob(f"{base_name}_[0-9]*.{ext}")
    if not existing_files:
        return f"{base_name}_1.{ext}"
    numbers = []
    for filename in existing_files:
        match = re.search(r'_([0-9]+)\.' + ext, filename)
        if match:
            numbers.append(int(match.group(1)))
    next_number = max(numbers) + 1 if numbers else 1
    return f"{base_name}_{next_number}.{ext}"

def main():
    # Load the exact locked-in base geometry
    x, y, poly_track, nx, ny, half_width = tc.load_spa_track_geometry()
    
    xo, yo = poly_track.exterior.xy
    
    if len(poly_track.interiors) > 0:
        xi, yi = poly_track.interiors[0].xy
    else:
        xi, yi = xo, yo

    fig, ax = plt.subplots(figsize=(14, 12))
    ax.set_facecolor('#fafafa')
    
    # Draw the wide asphalt surface and boundaries
    ax.fill(xo, yo, color=tc.COLOR_ROAD, alpha=0.95, zorder=2)
    if len(poly_track.interiors) > 0:
        ax.fill(xi, yi, color='#fafafa', alpha=1.0, zorder=2) 
        
    ax.plot(xo, yo, color=tc.COLOR_OUTER_WALL, linewidth=2.5, zorder=3, label='Outer Track Limits')
    ax.plot(xi, yi, color=tc.COLOR_INNER_WALL, linewidth=2.5, zorder=3, label='Inner Track Limits')

    # 🏁 BIG BLACK & WHITE CHEQUERED FINISH LINE
    s_x, s_y = x[0], y[0]
    n_x, n_y = nx[0], ny[0]  
    tx, ty = -n_y, n_x       
    
    cols = 10          # Fewer columns = bigger squares across the track width
    rows = 2           # 2 rows deep to make a clean grid
    square_len = 6.0   # Length of each square along the track (bigger squares)
    
    w_steps = np.linspace(-half_width, half_width, cols + 1)
    
    for r in range(rows):
        row_offset = r * square_len
        for c in range(cols):
            w0 = w_steps[c]
            w1 = w_steps[c+1]
            
            p1 = [s_x + w0*n_x + row_offset*tx, s_y + w0*n_y + row_offset*ty]
            p2 = [s_x + w1*n_x + row_offset*tx, s_y + w1*n_y + row_offset*ty]
            p3 = [s_x + w1*n_x + (row_offset + square_len)*tx, s_y + w1*n_y + (row_offset + square_len)*ty]
            p4 = [s_x + w0*n_x + (row_offset + square_len)*tx, s_y + w0*n_y + (row_offset + square_len)*ty]
            
            # Staggered black and white logic
            is_white = (r + c) % 2 == 0
            box_color = '#ffffff' if is_white else '#111111'
            
            polygon_box = patches.Polygon([p1, p2, p3, p4], closed=True, color=box_color, zorder=5)
            ax.add_patch(polygon_box)

    # Canvas Formatting
    ax.set_title(f"Spa Circuit Environment ({tc.TOTAL_HIGHWAY_WIDTH}m Wide)", fontsize=15, fontweight='bold', pad=15)
    ax.set_xlabel("X Axis Simulation Coordinates (Meters)", fontweight='bold')
    ax.set_ylabel("Y Axis Simulation Coordinates (Meters)", fontweight='bold')
    ax.grid(True, linestyle='--', alpha=0.4)
    ax.axis('equal')  
    ax.legend(loc='best')
    
    output_filename = get_next_sequence_filename()
    plt.savefig(output_filename, dpi=300, bbox_inches='tight')
    print(f"✔ File created successfully: {output_filename}")

if __name__ == "__main__":
    main()