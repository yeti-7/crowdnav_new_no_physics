import sys
import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.animation as animation
from shapely.geometry import Point
import track_config as tc
import glob
import re

def get_next_gif_filename(base_name="spa_simulation", ext="gif"):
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

def generate_simulation_gif(robot_trajectory, car_radius):
    output_gif = get_next_gif_filename()
    print(f"🎬 Processing data stream into diagnostic lap animation: {output_gif}...")
    
    FRAME_SKIP = 10  
    sampled_trajectory = robot_trajectory[::FRAME_SKIP]
    if robot_trajectory[-1] not in sampled_trajectory:
        sampled_trajectory.append(robot_trajectory[-1])

    x, y, poly_track, nx, ny, half_width = tc.load_spa_track_geometry()
    xo, yo = poly_track.exterior.xy
    
    fig, ax = plt.subplots(figsize=(10, 8), dpi=100)
    ax.set_facecolor('#fafafa')
    
    ax.fill(xo, yo, color=tc.COLOR_ROAD, alpha=0.95, zorder=1)
    if len(poly_track.interiors) > 0:
        xi, yi = poly_track.interiors[0].xy
        ax.fill(xi, yi, color='#fafafa', alpha=1.0, zorder=2)
        ax.plot(xi, yi, color=tc.COLOR_INNER_WALL, linewidth=1.5, zorder=3)
    ax.plot(xo, yo, color=tc.COLOR_OUTER_WALL, linewidth=1.5, zorder=3)

    ax.plot([x[0] - half_width*nx[0], x[0] + half_width*nx[0]], 
            [y[0] - half_width*ny[0], y[0] + half_width*ny[0]], 
            color='#ffffff', linewidth=3.5, zorder=4)

    path_line, = ax.plot([], [], color='#f1c40f', linewidth=2.5, zorder=5, label='F1 Car Trail')
    robot_body = patches.Circle((0, 0), radius=car_radius, color='#e74c3c', edgecolor='black', zorder=6, label='F1 Car (2.8m)')
    ax.add_patch(robot_body)

    ax.set_title(f"Spa Diagnostic Simulator: ON-RAILS MODE", fontsize=11, fontweight='bold')
    ax.axis('equal')
    ax.legend(loc='upper right')

    def update(frame_idx):
        current_trail = sampled_trajectory[:frame_idx+1]
        t_x, t_y = zip(*current_trail)
        path_line.set_data(t_x, t_y)
        
        current_x = sampled_trajectory[frame_idx][0]
        current_y = sampled_trajectory[frame_idx][1]
        robot_body.center = (current_x, current_y)
        
        VIEW_WINDOW = 150.0  
        ax.set_xlim(current_x - VIEW_WINDOW, current_x + VIEW_WINDOW)
        ax.set_ylim(current_y - VIEW_WINDOW, current_y + VIEW_WINDOW)
        
        return path_line, robot_body

    ani = animation.FuncAnimation(fig, update, frames=len(sampled_trajectory), interval=20, blit=False)
    ani.save(output_gif, writer='pillow', fps=30)
    
    plt.clf()
    plt.close(fig)
    print(f"✔ SUCCESS: Diagnostic video saved to: {output_gif}")

def main():
    print("🚀 Launching 'On-Rails' Diagnostic Track Tester...")
    
    track_x, track_y, poly_track, nx, ny, half_width = tc.load_spa_track_geometry()
    num_waypoints = len(track_x)
    
    car_radius = 2.8  
    robot_trajectory = []
    completed_laps = 0
    step_count = 0
    
    MAX_STEPS = num_waypoints * 2 

    print(f"\n🟢 GREEN LIGHT: F1 Car is locked to the track rails. Lap 1 begins!")

    current_idx = 0

    while step_count < MAX_STEPS:
        car_px = track_x[current_idx]
        car_py = track_y[current_idx]
        
        robot_trajectory.append((car_px, car_py))
        current_idx += 1
        
        if current_idx >= num_waypoints:
            current_idx = 0  
            completed_laps += 1
            if completed_laps < 2:
                print(f"🏁 LAP COMPLETE! Successfully finished Lap {completed_laps}. Tearing into Lap {completed_laps + 1}!")
            else:
                print(f"🏁 LAP COMPLETE! Successfully finished Lap {completed_laps}.")
            
        step_count += 1
        
    print(f"\n=============================================")
    print(f"📊 FINAL DIAGNOSTIC REPORT")
    print(f"=============================================")
    print(f"Total Completed Laps Around Spa : {completed_laps}")
    print(f"Total Waypoint Steps Traversed  : {step_count}")
    print(f"=============================================\n")
    
    generate_simulation_gif(robot_trajectory, car_radius)

# 🚀 MOVED OUTSIDE OF ALL FUNCTIONS TO THE MAIN SCOPE
if __name__ == "__main__":
    main()