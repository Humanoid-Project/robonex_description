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
    ├── ver3_model.py
    ├── build_mjcf.py
    ├── build_isaac_urdf.py
    ├── build_closed_loop_mesh.py
    ├── build_closed_loop_box.py
    └── apply_physical_loops.py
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

## Generate

### `scripts/ver3_model.py`

| Command | Option | Default | Description |
| --- | --- | --- | --- |
| `install` | `--package` | `Required` | Windows package folder (`ver3.urdf`, `loop_closures.yaml`, `meshes/`) |
| `constants` | `--seed-limits-only` | Off | Write only `provisional_limits` (first build, before `scene_full_fixed.xml` exists) |
| `loops` | `--pose` | `zero` | Pose to check (`zero`, `home`) |
| - | `--scene` | `mjcf/scene_full.xml` | MuJoCo scene to check |
| - | `--tol` | `1e-06` | Residual tolerance in m (exit 1 above it) |
| `check` | - | - | Counts, total mass, SPD inertias, L/R mirror, motor joints present |

Joint values from robonex-common are looked up by motor ID (`scripts/robonex_data_ver3.py`): legs 1–12, arms 16–25,
neck yaw 26, neck pitch 27.

```bash
# Example
cd ~/humanoid_project/robonex-description

.venv/bin/python -I robots/ver3_description/scripts/ver3_model.py install --package "$HOME/Downloads/new5_urdf"
.venv/bin/python -I robots/ver3_description/scripts/ver3_model.py constants --seed-limits-only
.venv/bin/python -I robots/ver3_description/scripts/build_mjcf.py --variant full --fixed-base
.venv/bin/python -I robots/ver3_description/scripts/ver3_model.py constants

# checks
.venv/bin/python -I robots/ver3_description/scripts/ver3_model.py loops --pose home
.venv/bin/python -I robots/ver3_description/scripts/ver3_model.py check
```

| Output | Description |
| --- | --- |
| `meshes/`, `config/loop_closures.yaml`, `urdf/ver3_description.urdf` | `install` |
| `config/ver3_constants.json` | `constants` |

<br>

### `scripts/build_mjcf.py`

| Command | Option | Default | Description |
| --- | --- | --- | --- |
| - | `--variant` | `full` | Model variant (`full`, `legs`) |
| - | `--fixed-base` | Off | Weld the base in mid-air so the legs swing free |

```bash
# Example
.venv/bin/python -I robots/ver3_description/scripts/build_mjcf.py --variant full
.venv/bin/python -I robots/ver3_description/scripts/build_mjcf.py --variant full --fixed-base
.venv/bin/python -I robots/ver3_description/scripts/build_mjcf.py --variant legs
.venv/bin/python -I robots/ver3_description/scripts/build_mjcf.py --variant legs --fixed-base
```

| Output | Description |
| --- | --- |
| `mjcf/ver3_<variant>.xml`, `mjcf/scene_<variant>.xml` | No option |
| `mjcf/ver3_<variant>_fixed.xml`, `mjcf/scene_<variant>_fixed.xml` | `--fixed-base` |

<br>

### `scripts/build_isaac_urdf.py`

| Command | Option | Default | Description |
| --- | --- | --- | --- |
| - | `--variant` | `full` | Model variant (`full`, `legs`) |
| - | `--collision` | `mesh` | Collision geometry source (`mesh`, `box`) |

```bash
# Example
.venv/bin/python -I robots/ver3_description/scripts/build_isaac_urdf.py --variant full --collision mesh
.venv/bin/python -I robots/ver3_description/scripts/build_isaac_urdf.py --variant full --collision box
.venv/bin/python -I robots/ver3_description/scripts/build_isaac_urdf.py --variant legs --collision mesh
.venv/bin/python -I robots/ver3_description/scripts/build_isaac_urdf.py --variant legs --collision box
```

| Output | Description |
| --- | --- |
| `urdf/ver3_<variant>_closed_loop_<collision>.urdf` | Isaac URDF for the variant and collision |

<br>

### `scripts/build_closed_loop_<collision>.py`

```bash
# Example
.venv/bin/python -I robots/ver3_description/scripts/build_closed_loop_mesh.py --variant full
.venv/bin/python -I robots/ver3_description/scripts/build_closed_loop_box.py --variant full
```

<br>

### `scripts/ros_package.py`

| Command | Option | Default | Description |
| --- | --- | --- | --- |
| - | `--version` | `Required` | Package to write (`ver1`, `ver2`, `ver3`) |
| - | `--maintainer` | `RoboNex` | `package.xml` maintainer name |
| - | `--email` | `hyundiego@hanyang.ac.kr` | `package.xml` maintainer email |

```bash
# Example
.venv/bin/python -I scripts/ros_package.py --version ver3
```

| Output | Description |
| --- | --- |
| `xacro/`, `config/joint_names.yaml`, `config/display.rviz`, `launch/display.launch.py`, `CMakeLists.txt`, `package.xml` | ROS 2 package files |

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

`conda activate isaacsim` assumes the env exists — see [`robonex-common/setup/SETUP.md`](https://github.com/Humanoid-Project/robonex-common/blob/main/setup/SETUP.md).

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
