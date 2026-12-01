# ver1_description

## Structure

```text
ver1_description/
├── README.md
├── CMakeLists.txt
├── package.xml
├── config/
│   ├── loop_closures.yaml         knee and ankle loop closures, actuated joints
│   ├── joint_names.yaml           actuated joints (generated)
│   └── display.rviz
├── launch/
│   └── display.launch.py
├── meshes/                        link and actuator STL meshes
├── urdf/
│   ├── ver1_description.urdf      Ver.1 lower body
│   ├── ver1_closed_loop_mesh.urdf
│   └── ver1_closed_loop_box.urdf
├── xacro/
│   ├── robot.xacro                ver1_description.urdf with package:// mesh paths (generated)
│   └── materials.xacro
├── mjcf/
│   └── ver1.xml, scene.xml, ver1_fixed.xml, scene_fixed.xml
└── usd/
    ├── robonex_closed_loop_mesh/  committed Isaac USD (record)
    └── robonex_closed_loop_box/
```

<br>

## Build

### `colcon build`

```bash
# Example
mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src
ln -s ~/humanoid_project/robonex-description/robots/ver1_description .
cd ~/ros2_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select ver1_description
```

<br>

## Display

### `display.launch.py`

| Command | Option | Default | Description |
| --- | --- | --- | --- |
| - | `gui` | `true` | Joint sliders (`joint_state_publisher_gui`); `false` publishes zeros |
| - | `rviz` | `true` | Start rviz2 with `config/display.rviz` |

```bash
# Example
source ~/ros2_ws/install/setup.bash
ros2 launch ver1_description display.launch.py
```

<br>

## MuJoCo

```bash
# Example
cd ~/humanoid_project/robonex-description
python3 -m mujoco.viewer --mjcf=robots/ver1_description/mjcf/scene.xml
python3 -m mujoco.viewer --mjcf=robots/ver1_description/mjcf/scene_fixed.xml
```
