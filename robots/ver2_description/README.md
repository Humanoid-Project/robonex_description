# ver2_description

## Structure

```text
ver2_description/
├── README.md
├── CMakeLists.txt
├── package.xml
├── config/
│   ├── ver2_constants.json        training limits, default pose, heights, collision boxes
│   ├── loop_closures.yaml         knee and ankle loop closures, actuated joints
│   ├── motor_physics.yaml         armature per motor model (RobStride spec)
│   ├── joint_names.yaml           actuated joints (generated)
│   └── display.rviz
├── launch/
│   └── display.launch.py
├── meshes/                        level-sole zero pose; battery and E-stop in base_link; simplified actuator cylinders
├── urdf/
│   ├── ver2_description.urdf      Ver.2-4 edu, 24.62 kg, neck_pitch_joint revolute, d435_link camera frame
│   ├── ver2_edu_closed_loop_mesh.urdf
│   └── ver2_edu_closed_loop_box.urdf
├── xacro/
│   ├── robot.xacro                ver2_description.urdf with package:// mesh paths (generated)
│   └── materials.xacro
├── mjcf/
│   └── ver2_edu.xml, scene_edu.xml, ver2_edu_fixed.xml, scene_edu_fixed.xml
├── usd/                           Isaac USD, converted locally (gitignored)
└── scripts/
    └── apply_physical_loops.py    closes the knee and ankle loops in a converted USD
```

MJCF actuators are torque `<motor>`s (no gains): the controller applies `τ = kp·(q* − q) − kd·q̇`.

The MuJoCo and Isaac models fix `neck_pitch_joint` at 0 rad.

<br>

## Build

### `colcon build`

```bash
# Example
mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src
ln -s ~/humanoid_project/robonex-description/robots/ver2_description .
cd ~/ros2_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select ver2_description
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
ros2 launch ver2_description display.launch.py
```

<br>

## MuJoCo

```bash
# Example
cd ~/humanoid_project/robonex-description
python3 -m mujoco.viewer --mjcf=robots/ver2_description/mjcf/scene_edu.xml
python3 -m mujoco.viewer --mjcf=robots/ver2_description/mjcf/scene_edu_fixed.xml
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
  $PWD/robots/ver2_description/urdf/ver2_edu_closed_loop_mesh.urdf \
  $PWD/robots/ver2_description/usd/ver2_edu_closed_loop_mesh/ver2_edu_closed_loop_mesh.usd \
  --joint-stiffness 40.0 --joint-damping 2.0 --headless
```

<br>

### `scripts/apply_physical_loops.py`

| Command | Option | Default | Description |
| --- | --- | --- | --- |
| - | `usd_path` | `Required` | USD to close the loops in |

```bash
# Example
~/IsaacLab/isaaclab.sh -p robots/ver2_description/scripts/apply_physical_loops.py \
  robots/ver2_description/usd/ver2_edu_closed_loop_mesh/ver2_edu_closed_loop_mesh.usd --headless
```
