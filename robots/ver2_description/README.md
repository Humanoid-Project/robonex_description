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
    ├── build_mjcf.py
    ├── build_isaac_urdf.py
    ├── build_closed_loop_mesh.py
    ├── build_closed_loop_box.py
    └── apply_physical_loops.py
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

## Generate

### `scripts/model_tools.py`

Repo-root [`scripts/`](../../#scripts), run with `--version ver2`. Order: `build` → `build_mjcf.py --fixed-base` →
`constants` → `build_mjcf.py` → `build_isaac_urdf.py` → `loops`, `check`, `limits`.

```bash
# Example
cd ~/humanoid_project/robonex-description

.venv/bin/python -I scripts/model_tools.py --version ver2 build --package "$HOME/Downloads/new4_urdf"
.venv/bin/python -I robots/ver2_description/scripts/build_mjcf.py --variant edu --fixed-base
.venv/bin/python -I scripts/model_tools.py --version ver2 constants

# first build without ver2_constants.json
.venv/bin/python -I scripts/model_tools.py --version ver2 constants --seed-limits-only

# checks
.venv/bin/python -I scripts/model_tools.py --version ver2 loops --pose home
.venv/bin/python -I scripts/model_tools.py --version ver2 check
.venv/bin/python -I scripts/model_tools.py --version ver2 limits --variant edu
```

| Output | Description |
| --- | --- |
| `meshes/`, `config/loop_closures.yaml`, `urdf/ver2_description.urdf` | `build` |
| `config/ver2_constants.json` | `constants` |

<br>

### `scripts/build_mjcf.py`

| Command | Option | Default | Description |
| --- | --- | --- | --- |
| - | `--variant` | `edu` | Model variant (`edu`) |
| - | `--fixed-base` | Off | Weld the base in mid-air so the legs swing free |

```bash
# Example
.venv/bin/python -I robots/ver2_description/scripts/build_mjcf.py --variant edu
.venv/bin/python -I robots/ver2_description/scripts/build_mjcf.py --variant edu --fixed-base
```

| Output | Description |
| --- | --- |
| `mjcf/ver2_edu.xml`, `mjcf/scene_edu.xml` | No option |
| `mjcf/ver2_edu_fixed.xml`, `mjcf/scene_edu_fixed.xml` | `--fixed-base` |

<br>

### `scripts/build_isaac_urdf.py`

| Command | Option | Default | Description |
| --- | --- | --- | --- |
| - | `--variant` | `edu` | Model variant (`edu`) |
| - | `--collision` | `mesh` | Collision geometry source (`mesh`, `box`) |

```bash
# Example
.venv/bin/python -I robots/ver2_description/scripts/build_isaac_urdf.py --variant edu --collision mesh
.venv/bin/python -I robots/ver2_description/scripts/build_isaac_urdf.py --variant edu --collision box
```

| Output | Description |
| --- | --- |
| `urdf/ver2_edu_closed_loop_<collision>.urdf` | Isaac URDF for the collision |

<br>

### `scripts/build_closed_loop_<collision>.py`

```bash
# Example
.venv/bin/python -I robots/ver2_description/scripts/build_closed_loop_mesh.py --variant edu
.venv/bin/python -I robots/ver2_description/scripts/build_closed_loop_box.py --variant edu
```

<br>

### `scripts/ros_package.py`

Repo-root [`scripts/`](../../#scripts).

```bash
# Example
.venv/bin/python -I scripts/ros_package.py --version ver2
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

`conda activate isaacsim` assumes the env exists — see [`robonex-common/setup/SETUP.md`](https://github.com/Humanoid-Project/robonex-common/blob/main/setup/SETUP.md).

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
