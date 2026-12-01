# ver3_description

## Structure

```text
ver3_description/
├── README.md
├── CMakeLists.txt
├── package.xml
├── config/
│   ├── ver3_constants.json        training limits, default pose, heights, collision boxes, motor IDs
│   ├── loop_closures.yaml         knee and ankle loop closures, actuated joints
│   ├── motor_physics.yaml         armature per motor model (RobStride spec)
│   ├── joint_names.yaml           actuated joints, policy order, motor IDs (generated)
│   └── display.rviz
├── launch/
│   └── display.launch.py
├── meshes/                        67 STL (zero pose: legs straight, upper arms down, elbows 90°, head forward)
├── urdf/
│   ├── ver3_description.urdf      Fusion package URDF (29.711 kg, G1-format names, limits ±π)
│   ├── ver3_full_closed_loop_mesh.urdf
│   ├── ver3_full_closed_loop_box.urdf
│   ├── ver3_legs_closed_loop_mesh.urdf
│   └── ver3_legs_closed_loop_box.urdf
├── xacro/
│   ├── robot.xacro                ver3_description.urdf with package:// mesh paths (generated)
│   └── materials.xacro
├── mjcf/
│   ├── ver3_full.xml, scene_full.xml, ver3_full_fixed.xml, scene_full_fixed.xml
│   └── ver3_legs.xml, scene_legs.xml, ver3_legs_fixed.xml, scene_legs_fixed.xml
├── usd/                           Isaac USD, converted locally (gitignored)
└── scripts/
    └── apply_physical_loops.py    closes the knee and ankle loops in a converted USD
```

MJCF actuators are torque `<motor>`s (no gains): the controller applies `τ = kp·(q* − q) − kd·q̇`.

| Variant | Actuators | Upper body |
| --- | --- | --- |
| `full` | 24 (legs 12, arms 10, neck 2) | Position actuators held by PD |
| `legs` | 12 legs | Arms and neck fixed at 0 rad |

<br>

## Build

### `colcon build`

```bash
# Example
mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src
ln -s ~/humanoid_project/robonex-description/robots/ver3_description .
cd ~/ros2_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select ver3_description
```

<br>

## Display

### `display.launch.py`

| Command | Option | Default | Description |
| --- | --- | --- | --- |
| - | `gui` | `true` | Joint sliders (`joint_state_publisher_gui`); `false` publishes zeros |
| - | `rviz` | `true` | Start rviz2 with `config/display.rviz` |

The URDF is a tree: the slider for a passive closed-loop joint moves it alone.

```bash
# Example
source ~/ros2_ws/install/setup.bash
ros2 launch ver3_description display.launch.py

ros2 launch ver3_description display.launch.py gui:=false
```

<br>

## MuJoCo

```bash
# Example
cd ~/humanoid_project/robonex-description
python3 -m mujoco.viewer --mjcf=robots/ver3_description/mjcf/scene_full.xml
python3 -m mujoco.viewer --mjcf=robots/ver3_description/mjcf/scene_full_fixed.xml
```

<br>

## Isaac

### `convert_urdf.py`

`conda activate isaacsim` assumes an Isaac Lab conda env named `isaacsim`.

```bash
# Example
cd ~/humanoid_project/robonex-description
conda activate isaacsim

~/IsaacLab/isaaclab.sh -p ~/IsaacLab/scripts/tools/convert_urdf.py \
  $PWD/robots/ver3_description/urdf/ver3_full_closed_loop_mesh.urdf \
  $PWD/robots/ver3_description/usd/ver3_full_closed_loop_mesh/ver3_full_closed_loop_mesh.usd \
  --joint-stiffness 40.0 --joint-damping 2.0 --headless
```

<br>

### `scripts/apply_physical_loops.py`

| Command | Option | Default | Description |
| --- | --- | --- | --- |
| - | `usd_path` | `Required` | USD to close the loops in |

```bash
# Example
~/IsaacLab/isaaclab.sh -p robots/ver3_description/scripts/apply_physical_loops.py \
  robots/ver3_description/usd/ver3_full_closed_loop_mesh/ver3_full_closed_loop_mesh.usd --headless
```
