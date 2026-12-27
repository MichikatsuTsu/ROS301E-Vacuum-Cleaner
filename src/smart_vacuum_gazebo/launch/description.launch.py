
import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():

    pkg_path = get_package_share_directory(
        'smart_vacuum_gazebo'
    )

    xacro_file = os.path.join(
        pkg_path, 'urdf', 'vacuum.urdf.xacro'
    )

    use_camera = LaunchConfiguration('use_camera')

    robot_description = ParameterValue(
        Command([
            'xacro ',
            xacro_file,
            ' use_camera:=',
            use_camera
        ]),
        value_type=str
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'use_camera',
            default_value='true'
        ),

        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            parameters=[{
                'robot_description': robot_description,
                'use_sim_time': True
            }],
            output='screen'
        )
    ])
