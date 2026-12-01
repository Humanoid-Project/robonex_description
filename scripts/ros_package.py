#!/usr/bin/env python3
import argparse
import json
import os
import re

import yaml

HERE = os.path.dirname(os.path.realpath(__file__))
REPO = os.path.dirname(HERE)
VERSIONS = ("ver1", "ver2", "ver3")
INSTALL_DIRS = ("config", "launch", "meshes", "mjcf", "urdf", "xacro")
TOP_MATERIAL = re.compile(r"^    <material name=\"[^\"]+\">\n(?:        .*\n)*?    </material>\n\n?", re.M)

PACKAGE_XML = """<?xml version="1.0"?>
<?xml-model href="http://download.ros.org/schema/package_format3.xsd" schematypens="http://www.w3.org/2001/XMLSchema"?>
<package format="3">
  <name>{pkg}</name>
  <version>1.0.0</version>
  <description>RoboNex {title} robot description: URDF, xacro, meshes, MuJoCo MJCF and Isaac closed-loop URDFs</description>
  <maintainer email="{email}">{maintainer}</maintainer>
  <license>CC-BY-NC-SA-4.0</license>

  <buildtool_depend>ament_cmake</buildtool_depend>

  <exec_depend>joint_state_publisher</exec_depend>
  <exec_depend>joint_state_publisher_gui</exec_depend>
  <exec_depend>robot_state_publisher</exec_depend>
  <exec_depend>rviz2</exec_depend>
  <exec_depend>xacro</exec_depend>

  <export>
    <build_type>ament_cmake</build_type>
  </export>
</package>
"""

CMAKELISTS = """cmake_minimum_required(VERSION 3.8)
project({pkg})

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY {dirs}
  DESTINATION share/${{PROJECT_NAME}}
)

ament_package()
"""

LAUNCH = '''import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    share = get_package_share_directory("{pkg}")
    robot_description = ParameterValue(
        Command(["xacro ", os.path.join(share, "xacro", "robot.xacro")]), value_type=str
    )
    gui = LaunchConfiguration("gui")
    return LaunchDescription([
        DeclareLaunchArgument("gui", default_value="true"),
        DeclareLaunchArgument("rviz", default_value="true"),
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            parameters=[{{"robot_description": robot_description}}],
        ),
        Node(package="joint_state_publisher_gui", executable="joint_state_publisher_gui", condition=IfCondition(gui)),
        Node(package="joint_state_publisher", executable="joint_state_publisher", condition=UnlessCondition(gui)),
        Node(
            package="rviz2",
            executable="rviz2",
            arguments=["-d", os.path.join(share, "config", "display.rviz")],
            condition=IfCondition(LaunchConfiguration("rviz")),
        ),
    ])
'''

RVIZ = """Panels:
  - Class: rviz_common/Displays
    Name: Displays
Visualization Manager:
  Class: ""
  Displays:
    - Class: rviz_default_plugins/Grid
      Name: Grid
      Enabled: true
      Reference Frame: <Fixed Frame>
    - Class: rviz_default_plugins/RobotModel
      Name: RobotModel
      Enabled: true
      Description Source: Topic
      Description Topic:
        Value: /robot_description
      Visual Enabled: true
      Collision Enabled: false
    - Class: rviz_default_plugins/TF
      Name: TF
      Enabled: false
  Global Options:
    Fixed Frame: base_link
    Background Color: 48; 48; 48
  Tools:
    - Class: rviz_default_plugins/MoveCamera
  Views:
    Current:
      Class: rviz_default_plugins/Orbit
      Distance: 2.2
      Focal Point:
        X: 0
        Y: 0
        Z: -0.3
      Pitch: 0.35
      Yaw: 0.8
"""


def xacro_files(urdf_text, pkg):
    materials = TOP_MATERIAL.findall(urdf_text)
    body = TOP_MATERIAL.sub("", urdf_text)
    body = body.replace('filename="../meshes/', 'filename="package://%s/meshes/' % pkg)
    if "../meshes/" in body:
        raise SystemExit("%s: a mesh path is not ../meshes/<file>" % pkg)
    head = re.search(r"<robot name=\"([^\"]+)\"[^>]*>\n", body)
    if not head:
        raise SystemExit("%s: no <robot name=...> line" % pkg)
    robot_tag = '<robot name="%s" xmlns:xacro="http://www.ros.org/wiki/xacro">\n' % head.group(1)
    include = '\n    <xacro:include filename="$(find %s)/xacro/materials.xacro"/>\n' % pkg
    body = body[:head.start()] + robot_tag + include + body[head.end():]
    mat = ('<?xml version="1.0"?>\n<robot xmlns:xacro="http://www.ros.org/wiki/xacro">\n\n'
           + "".join(m if m.endswith("\n\n") else m + "\n" for m in materials) + "</robot>\n")
    return body, mat


def joint_names(root, version):
    loops = yaml.safe_load(open(os.path.join(root, "config", "loop_closures.yaml"), encoding="utf-8"))
    out = {"robot": version, "actuated_joints": list(loops.get("actuated_joints", []))}
    constants = os.path.join(root, "config", "%s_constants.json" % version)
    if version != "ver1" and os.path.exists(constants):
        c = json.load(open(constants, encoding="utf-8"))
        for key in ("policy_joint_order", "leg_joints", "upper_body_joints", "motor_id_by_joint"):
            if key in c:
                out[key] = c[key]
    return out


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("wrote", os.path.relpath(path, REPO))


def main():
    p = argparse.ArgumentParser(description="Write the ROS 2 package files of robots/<version>_description from its URDF.")
    p.add_argument("--version", choices=VERSIONS, required=True)
    p.add_argument("--maintainer", default="RoboNex")
    p.add_argument("--email", default="maintainer@robonex.invalid")
    a = p.parse_args()
    pkg = "%s_description" % a.version
    root = os.path.join(REPO, "robots", pkg)
    urdf = open(os.path.join(root, "urdf", "%s.urdf" % pkg), encoding="utf-8").read()
    robot, mat = xacro_files(urdf, pkg)
    write(os.path.join(root, "xacro", "robot.xacro"), robot)
    write(os.path.join(root, "xacro", "materials.xacro"), mat)
    write(os.path.join(root, "config", "joint_names.yaml"),
          yaml.safe_dump(joint_names(root, a.version), sort_keys=False, default_flow_style=None, width=120))
    write(os.path.join(root, "config", "display.rviz"), RVIZ)
    write(os.path.join(root, "launch", "display.launch.py"), LAUNCH.format(pkg=pkg))
    dirs = " ".join(d for d in INSTALL_DIRS if os.path.isdir(os.path.join(root, d)) or d in ("launch", "xacro"))
    write(os.path.join(root, "CMakeLists.txt"), CMAKELISTS.format(pkg=pkg, dirs=dirs))
    write(os.path.join(root, "package.xml"),
          PACKAGE_XML.format(pkg=pkg, title={"ver1": "Ver.1", "ver2": "Ver.2", "ver3": "Ver.3"}[a.version],
                             maintainer=a.maintainer, email=a.email))


if __name__ == "__main__":
    main()
