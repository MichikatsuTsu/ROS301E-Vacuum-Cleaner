# ROS 301E • Smart vacuum in Gazebo

Homework II adds a wheel-free rigid body, lidar, camera and keyboard control to the [Homework I nodes](https://github.com/MichikatsuTsu/ROS301E-Vacuum-Cleaner/tree/main). The bridge forwards Twist commands to Gazebo and returns simulation time, odometry and sensor data. RViz2 uses `odom` as its fixed frame.

## Screencast and sensor views

[Watch or download the 1:59 screencast (WebM)](hw2_evidence/assets/HW2.webm)

The clip shows startup, keyboard driving with RViz2 and Gazebo side by side, and the laser response to added objects. The camera feed is visible in the paired captures below. The six individual command values appear on page 6 of the report.

| Before moving the box | After moving the box |
|---|---|
| ![Gazebo and RViz2 before](hw2_evidence/V1/V1_before.png) | ![Gazebo and RViz2 after](hw2_evidence/V1/V1_after.png) |

To display the camera and scan together, open [screencast.rviz](hw2_evidence/screencast.rviz) using RViz2 **File → Open Config** after launching the simulation.

## Install and build

Local versions on Ubuntu 22.04 with ROS 2 Humble Desktop and Gazebo Fortress (Ignition Gazebo 6.18.0)

| Dependency | Version |
|---|---|
| ros_gz_sim and ros_gz_bridge | 0.244.27 |
| rclcpp / tf2_ros | 16.0.21 / 0.25.24 |
| robot_state_publisher / xacro | 3.0.3 / 2.1.1 |
| RViz2 / teleop_twist_keyboard | 11.2.30 / 2.4.1 |

With the Humble apt repository configured, run these commands in Bash on a graphical desktop.

```bash
sudo apt update
sudo apt install git python3-colcon-common-extensions python3-rosdep xterm \
  ros-humble-desktop ros-humble-ros-gz ros-humble-xacro \
  ros-humble-teleop-twist-keyboard ros-humble-tf2-tools \
  ros-humble-rqt-graph ros-humble-rqt-plot ros-humble-ros2bag
source /opt/ros/humble/setup.bash
git clone --branch hw2 https://github.com/MichikatsuTsu/ROS301E-Vacuum-Cleaner.git vacuum_hw2
cd vacuum_hw2
# Run sudo rosdep init first if rosdep has never been initialized.
rosdep update
rosdep install --from-paths src --ignore-src -r -y
colcon build --packages-up-to smart_vacuum_gazebo
source install/setup.bash
```

## Launch

In each new terminal, source Humble and then `install/setup.bash` from the workspace root. Run one launch option at a time.

```bash
# Complete system with nondefault teleoperation limits
ros2 launch smart_vacuum_gazebo sim.launch.py speed:=0.3 turn:=1.2

# Model and fixed transforms only, optional camera (default true)
ros2 launch smart_vacuum_gazebo description.launch.py use_camera:=true

# Homework I alone, no launch arguments
ros2 launch smart_vacuum vacuum.launch.py
```

The full launch defaults to `speed:=0.2` m/s and `turn:=0.8` rad/s. Each of `use_camera`, `rviz`, `teleop` and `hw1` defaults to true. Set a flag to false to omit that component. The robot spawns at (10, -5, 0.5) m. In RViz2 add **Image** on `/camera/image_raw` and check **LaserScan** on `/scan`. Place three objects near the robot, one in front, then move the front object to compare both displays.

## Drive in the xterm window

| Keys | Movement |
|---|---|
| `i` / `,` | Forward / reverse |
| Shift+`j` / Shift+`l` | Strafe left / right |
| `j` / `l` | Rotate counterclockwise / clockwise |
| `k` | Stop |
| `q` / `z` | Raise / lower both limits by 10% |

## Verification

The launch remaps the keyboard node to `/keyboard_teleop`. Check the limits before changing them with the keyboard. Run continuous commands in separate terminals.

```bash
ros2 param get /keyboard_teleop speed
ros2 param get /keyboard_teleop turn
ros2 topic echo /cmd_vel
ros2 run tf2_tools view_frames
ros2 run tf2_ros tf2_echo odom laser_link
rqt_graph
rqt_plot /cmd_vel/linear/x /odom/twist/twist/linear/x /cmd_vel/linear/y /odom/twist/twist/linear/y /cmd_vel/angular/z /odom/twist/twist/angular/z
```

For replay, record while driving for about 30 seconds. Stop recording with Ctrl+C, then stop the simulation. Run the last three commands in separate sourced terminals from the same workspace.

```bash
ros2 bag record -o hw2_run /scan /odom /tf /cmd_vel
ros2 launch smart_vacuum_gazebo description.launch.py
rviz2 -d "$(ros2 pkg prefix --share smart_vacuum_gazebo)/rviz/vacuum.rviz" --ros-args -p use_sim_time:=true
ros2 bag play hw2_run --clock
```

The description launch supplies the static transforms omitted from the bag. Use fixed frame `odom` and observe the scan and robot motion.

## Captured results

[TF tree](hw2_evidence/V2/frames_2026-12-27_18.30.53.pdf) · [Pose 1](hw2_evidence/V2/pose_1.txt) · [Pose 2](hw2_evidence/V2/pose_2.txt)

The saved poses show the laser at a constant height of 0.110 m as yaw changes from 0° to 52.850°. These earlier terminal captures show separate samples.

![Camera stream rate](hw2_evidence/assets/18-17-19.png)

![Earlier transform sample](hw2_evidence/assets/18-19-24.png)
![Later transform sample](hw2_evidence/assets/18-21-04.png)
