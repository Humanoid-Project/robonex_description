# RoboNex Description

## Setup
```bash
# Example
cd ~/humanoid_project
git clone https://github.com/Humanoid-Project/robonex-description.git
cd robonex-description
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# ROS 2 Humble (Ubuntu 22.04) workspace with the three description packages
mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src
ln -s ~/humanoid_project/robonex-description/robots/ver1_description .
ln -s ~/humanoid_project/robonex-description/robots/ver2_description .
ln -s ~/humanoid_project/robonex-description/robots/ver3_description .
cd ~/ros2_ws
source /opt/ros/humble/setup.bash
colcon build
source install/setup.bash
```

`robonex-common` is pinned in `requirements.txt` — see [`robonex-common/setup/SETUP.md`](https://github.com/Humanoid-Project/robonex-common/blob/main/setup/SETUP.md).

<br>

## Robots
| Package | Description | README |
| --- | --- | :---: |
| `robots/ver1_description` | Ver.1 lower body: meshes, URDF, closed-loop MJCF and Isaac USD | [📖](robots/ver1_description/) |
| `robots/ver2_description` | Ver.2 `edu` (Ver.2-4, measured part masses): battery and E-stop merged into `base_link`, head fixed at 0 rad, `d435_link` camera frame (24.62 kg) | [📖](robots/ver2_description/) |
| `robots/ver3_description` | Ver.3 full body: legs as Ver.2-4, two 5-DOF arms, 2-DOF neck, head; G1-format joint names, elbows 90° at zero; MuJoCo/Isaac variants `full` (24 actuators) and `legs` (arms and neck fixed) (29.71 kg) | [📖](robots/ver3_description/) |
| `robots/legacy_paths.yaml` | Pre-2026-12 paths (`ver3/mujoco/robot/full/scene.xml`, ...) mapped to the package paths, with the old and new MuJoCo bundle sha256 of every scene | - |

```bash
# Example
ros2 launch ver3_description display.launch.py
python3 -m mujoco.viewer --mjcf=robots/ver3_description/mjcf/scene_full.xml
```

<br>

## Scripts

Used by every package (`ver1_description` keeps its own `scripts/model_io.py`). The scripts under
`robots/<version>_description/scripts/` import `model_io.py` and `robonex_data*.py` from here and pass their own version.

```text
scripts/
├── model_io.py              VERSIONS table (variants, constants file), URDF/YAML parser
├── robonex_data.py          ver2 build constants read from config/ver2_constants.json
├── robonex_data_ver3.py     ver3 joint table (G1 names -> robonex-common motor IDs, gains, limits) and constants
├── model_tools.py           build, constants, loops, limits, check (ver2)
├── ros_package.py           xacro, joint_names.yaml, launch, rviz, package.xml, CMakeLists.txt of a package
├── parts/                   rs02.stl, rs03.stl — simplified actuator meshes placed by `build`; rs05.stl, d435i.stl camera box (not placed)
└── REPORT_fusion_v14.md     Ver.2-2 Fusion export report
```

### `scripts/model_tools.py`

| Command | Option | Default | Description |
| --- | --- | --- | --- |
| - | `--version` | `Required` | Model package (`ver2`) |
| `build` | `--package` | `Required` | Fusion 360 export folder (`ver2-4_Edu.urdf`, `ver2-3_Edu.urdf` or `urdf/robonex.urdf`, `loop_closures.yaml`, `meshes/`); writes `meshes/`, `config/loop_closures.yaml`, `urdf/ver2_description.urdf` |
| `constants` | `--seed-limits-only` | Off | Write only `provisional_limits` (first build, before `scene_edu_fixed.xml` exists) |
| `loops` | `--pose` | `zero` | Pose to check (`zero`, `home`) |
| - | `--scene` | `mjcf/scene_edu_fixed.xml` | MuJoCo scene to check |
| - | `--tol` | `1e-06` | Residual tolerance in m (exit 1 above it) |
| `limits` | `--variant` | `edu` | Model variant of the selected version |
| `check` | `--urdf` | `urdf/ver2_description.urdf` | URDF to check |

```bash
# Example
cd ~/humanoid_project/robonex-description

.venv/bin/python -I scripts/model_tools.py --version ver2 build --package "$HOME/Downloads/new4_urdf"
.venv/bin/python -I scripts/model_tools.py --version ver2 constants

# checks
.venv/bin/python -I scripts/model_tools.py --version ver2 loops --pose home
.venv/bin/python -I scripts/model_tools.py --version ver2 loops --pose home --scene robots/ver2_description/mjcf/scene_edu.xml
.venv/bin/python -I scripts/model_tools.py --version ver2 check
.venv/bin/python -I scripts/model_tools.py --version ver2 limits --variant edu
```

| Output | Description |
| --- | --- |
| `meshes/`, `config/loop_closures.yaml`, `urdf/ver2_description.urdf` | `build` |
| `config/ver2_constants.json` | `constants` |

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

## License

Licensed under [CC BY-NC-SA 4.0](LICENSE). Copyright 2026 RoboNex. Personal, academic and non-profit research use is welcome; commercial use requires a separate licence. See [NOTICE](NOTICE).
