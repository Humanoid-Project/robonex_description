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
├── usd/
│   ├── robonex_closed_loop_mesh/  committed Isaac USD (record)
│   └── robonex_closed_loop_box/
└── scripts/
    ├── model_io.py
    ├── robonex_data.py
    ├── build_mjcf.py
    ├── build_isaac_urdf.py
    ├── build_closed_loop_mesh.py
    ├── build_closed_loop_box.py
    ├── apply_physical_loops.py
    └── load_robonex.py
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

## Generate

### `scripts/build_mjcf.py`

| Command | Option | Default | Description |
| --- | --- | --- | --- |
| - | `--fixed-base` | Off | Weld the base in mid-air so the legs swing free |

```bash
# Example
cd ~/humanoid_project/robonex-description
.venv/bin/python -I robots/ver1_description/scripts/build_mjcf.py
.venv/bin/python -I robots/ver1_description/scripts/build_mjcf.py --fixed-base
```

| Output | Description |
| --- | --- |
| `mjcf/ver1.xml`, `mjcf/scene.xml` | No option |
| `mjcf/ver1_fixed.xml`, `mjcf/scene_fixed.xml` | `--fixed-base` |

<br>

### `scripts/build_isaac_urdf.py`

| Command | Option | Default | Description |
| --- | --- | --- | --- |
| - | `--collision` | `mesh` | Collision geometry source (`mesh`, `box`) |

```bash
# Example
.venv/bin/python -I robots/ver1_description/scripts/build_isaac_urdf.py --collision mesh
.venv/bin/python -I robots/ver1_description/scripts/build_isaac_urdf.py --collision box
```

| Output | Description |
| --- | --- |
| `urdf/ver1_closed_loop_<collision>.urdf` | Isaac URDF for the collision |

<br>

### `scripts/build_closed_loop_<collision>.py`

```bash
# Example
.venv/bin/python -I robots/ver1_description/scripts/build_closed_loop_mesh.py
.venv/bin/python -I robots/ver1_description/scripts/build_closed_loop_box.py
```

<br>

### `scripts/ros_package.py`

Repo-root [`scripts/`](../../#scripts).

```bash
# Example
.venv/bin/python -I scripts/ros_package.py --version ver1
```

<br>

## MuJoCo

```bash
# Example
cd ~/humanoid_project/robonex-description
python3 -m mujoco.viewer --mjcf=robots/ver1_description/mjcf/scene.xml
python3 -m mujoco.viewer --mjcf=robots/ver1_description/mjcf/scene_fixed.xml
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
  $PWD/robots/ver1_description/urdf/ver1_closed_loop_mesh.urdf \
  $PWD/robots/ver1_description/usd/robonex_closed_loop_mesh/robonex_closed_loop_mesh.usd \
  --joint-stiffness 40.0 --joint-damping 2.0 --headless
```

<br>

### `scripts/apply_physical_loops.py`

| Command | Option | Default | Description |
| --- | --- | --- | --- |
| - | `usd_path` | `Required` | USD to close the loops in |

```bash
# Example
~/IsaacLab/isaaclab.sh -p robots/ver1_description/scripts/apply_physical_loops.py \
  robots/ver1_description/usd/robonex_closed_loop_mesh/robonex_closed_loop_mesh.usd --headless
```

<br>

### `scripts/load_robonex.py`

| Command | Option | Default | Description |
| --- | --- | --- | --- |
| - | `--collision` | `mesh` | Variant collision (`mesh`, `box`) |
| - | `--spawn-height` | `1.085` | Spawn height (m) |
| - | `--headless` | Off | Run without the viewport |

```bash
# Example
cd ~/humanoid_project/robonex-description
conda activate isaacsim

~/IsaacLab/isaaclab.sh -p robots/ver1_description/scripts/load_robonex.py --collision mesh
~/IsaacLab/isaaclab.sh -p robots/ver1_description/scripts/load_robonex.py --collision box
```
