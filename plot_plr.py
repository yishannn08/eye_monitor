# SPDX-FileCopyrightText: 2026 CHAI YI SHAN
# SPDX-License-Identifier: BSD-3-Clause

import csv
import glob
import os


import matplotlib.pyplot as plt

files = sorted(glob.glob(os.path.expanduser('~/ros2_ws/src/eye_monitor/eye_logs/plr_*.csv')))
if not files:
    print('No CSV files found in ~/ros2_ws/src/eye_monitor/eye_logs/')
    raise SystemExit(1)

latest_csv = files[-1]
print(f'Plotting: {latest_csv}')

t_l, r_l = [], []
t_r, r_r = [], []

with open(latest_csv, 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        t = float(row['elapsed_s'])
        if row['l_radius_px']:
            t_l.append(t)
            r_l.append(float(row['l_radius_px']))
        if row['r_radius_px']:
            t_r.append(t)
            r_r.append(float(row['r_radius_px']))

plt.figure(figsize=(10, 5))
plt.plot(t_l, r_l, label='Left Eye (L)', marker='o', markersize=3, linewidth=1.5)
plt.plot(t_r, r_r, label='Right Eye (R)', marker='o', markersize=3, linewidth=1.5)
plt.xlabel('Time (s)')
plt.ylabel('Pupil Radius (px)')
plt.title('Pupil Light Reflex (PLR) Curve')
plt.legend()
plt.grid(True, linestyle='--', alpha=0.6)
plt.tight_layout()

out_img = latest_csv.replace('.csv', '.png')
plt.savefig(out_img, dpi=150)
print(f'Saved plot to: {out_img}')
plt.show()
