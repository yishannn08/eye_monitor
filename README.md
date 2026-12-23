# eye_monitor

A ROS 2 package for real-time dual-eye pupil tracking and pupil light reflex (PLR) logging using a standard USB camera.

## Overview

This package provides two ROS 2 nodes and a plotting utility:

* `eye_camera_node`: Captures grayscale video frames from a USB camera (640x480, MJPG, 15 FPS) and publishes them as ROS 2 image messages.
* `eye_monitor_node`: Subscribes to camera images, tracks both pupils inside side-by-side guide boxes (`L` and `R`), evaluates radius changes relative to a calibrated baseline, publishes an annotated debug image, and logs data to a CSV file.
* `plot_plr.py`: Generates a PLR time-series plot (`.png`) from the latest recorded CSV file in `eye_logs/`.

## Topics

| Node | Role | Topic Name | Message Type |
| :--- | :--- | :--- | :--- |
| `eye_camera_node` | Publish | `/eye/image_raw` | `sensor_msgs/msg/Image` |
| `eye_monitor_node` | Subscribe | `/eye/image_raw` | `sensor_msgs/msg/Image` |
| `eye_monitor_node` | Publish | `/eye/debug_image` | `sensor_msgs/msg/Image` |

## Requirements

### Tested Environment

* OS: Ubuntu 24.04 (WSL2)
* ROS 2: Jazzy Jalisco
* Python: 3.12

### Dependencies

* `rclpy`
* `sensor_msgs`
* `cv_bridge`
* `opencv-python` (`cv2`)
* `numpy`
* `matplotlib` (for `plot_plr.py`)

## Installation

1. Clone this repository into your ROS 2 workspace `src` directory:

```bash
$cd ~/ros2_ws/src$ git clone [https://github.com/yishannn08/eye_monitor.git](https://github.com/yishannn08/eye_monitor.git)

# eye_monitor

A ROS 2 package for real-time dual-eye pupil tracking and pupil light reflex (PLR) logging using a standard USB camera.

## Overview

This package provides two ROS 2 nodes and a plotting utility:

* `eye_camera_node`: Captures grayscale video frames from a USB camera (640x480, MJPG, 15 FPS) and publishes them as ROS 2 image messages.
* `eye_monitor_node`: Subscribes to camera images, tracks both pupils inside side-by-side guide boxes (`L` and `R`), evaluates radius changes relative to a calibrated baseline, publishes an annotated debug image, and logs data to a CSV file.
* `plot_plr.py`: Generates a PLR time-series plot (`.png`) from the latest recorded CSV file in `eye_logs/`.

## Topics

| Node | Role | Topic Name | Message Type |
| :--- | :--- | :--- | :--- |
| `eye_camera_node` | Publish | `/eye/image_raw` | `sensor_msgs/msg/Image` |
| `eye_monitor_node` | Subscribe | `/eye/image_raw` | `sensor_msgs/msg/Image` |
| `eye_monitor_node` | Publish | `/eye/debug_image` | `sensor_msgs/msg/Image` |

## Requirements

### Tested Environment

* OS: Ubuntu 24.04 (WSL2)
* ROS 2: Jazzy Jalisco
* Python: 3.12

### Dependencies

* `rclpy`
* `sensor_msgs`
* `cv_bridge`
* `opencv-python` (`cv2`)
* `numpy`
* `matplotlib` (for `plot_plr.py`)

## Installation

1. Clone this repository into your ROS 2 workspace `src` directory:

```bash
$cd ~/ros2_ws/src$ git clone [https://github.com/YOUR_GITHUB_USERNAME/eye_monitor.git](https://github.com/YOUR_GITHUB_USERNAME/eye_monitor.git)

# eye_monitor

A ROS 2 package for real-time dual-eye pupil tracking and pupil light reflex (PLR) logging using a standard USB camera.

## Overview

This package provides two ROS 2 nodes and a plotting utility:

* `eye_camera_node`: Captures grayscale video frames from a USB camera (640x480, MJPG, 15 FPS) and publishes them as ROS 2 image messages.
* `eye_monitor_node`: Subscribes to camera images, tracks both pupils inside side-by-side guide boxes (`L` and `R`), evaluates radius changes relative to a calibrated baseline, publishes an annotated debug image, and logs data to a CSV file.
* `plot_plr.py`: Generates a PLR time-series plot (`.png`) from the latest recorded CSV file in `eye_logs/`.

## Topics

| Node | Role | Topic Name | Message Type |
| :--- | :--- | :--- | :--- |
| `eye_camera_node` | Publish | `/eye/image_raw` | `sensor_msgs/msg/Image` |
| `eye_monitor_node` | Subscribe | `/eye/image_raw` | `sensor_msgs/msg/Image` |
| `eye_monitor_node` | Publish | `/eye/debug_image` | `sensor_msgs/msg/Image` |

## Requirements

### Tested Environment

* OS: Ubuntu 24.04 (WSL2)
* ROS 2: Jazzy Jalisco
* Python: 3.12

### Dependencies

* `rclpy`
* `sensor_msgs`
* `cv_bridge`
* `opencv-python` (`cv2`)
* `numpy`
* `matplotlib` (for `plot_plr.py`)

## Installation

1. Clone this repository into your ROS 2 workspace `src` directory:

```bash
$cd ~/ros2_ws/src$ git clone [https://github.com/YOUR_GITHUB_USERNAME/eye_monitor.git](https://github.com/YOUR_GITHUB_USERNAME/eye_monitor.git)

1. Build the package and source the workspace:

Bash
$ cd ~/ros2_ws
$colcon build --packages-select eye_monitor$ source install/setup.bash

Camera Setup
Linux
Check which video device index is assigned to your camera:

Bash
$ ls /dev/video*

By default, eye_camera_node opens /dev/video0. If your camera uses a different device (for example, /dev/video2), update the device index in eye_camera_node.py and rebuild:

Bash
$ cd ~/ros2_ws
$colcon build --packages-select eye_monitor$ source install/setup.bash

Windows (WSL2)
List connected USB devices in Windows PowerShell (Administrator) and note your camera's BUSID:

PowerShell
> usbipd list

Bind and attach the camera to WSL2 (replace <BUSID> with your camera's ID):

PowerShell
> usbipd bind --busid <BUSID>
> usbipd attach --wsl --busid <BUSID>

Verify the camera device in WSL2:

Bash
$ ls /dev/video*


Usage
Open three terminals (source the workspace in each terminal before running commands).

1. Start the camera node

Bash
$ source ~/ros2_ws/install/setup.bash
$ ros2 run eye_monitor eye_camera_node

2. Start the visualizer

Bash
$ source ~/ros2_ws/install/setup.bash
$ ros2 run rqt_image_view rqt_image_view /eye/debug_image

Align both eyes inside the L and R guide boxes before starting the monitor node.

3. Start the pupil monitor and CSV logger

Bash
$ source ~/ros2_ws/install/setup.bash
$ ros2 run eye_monitor eye_monitor_node

CSV logs are saved automatically to ~/ros2_ws/src/eye_monitor/eye_logs/. Press Ctrl+C to stop recording.

4. Plot the latest CSV log

Bash
$ python3 ~/ros2_ws/src/eye_monitor/plot_plr.py

The generated plot image (.png) is saved in the same directory as the CSV file.

License
This software package is licensed under the BSD-3-Clause License.

© 2026 CHAI YI SHAN
