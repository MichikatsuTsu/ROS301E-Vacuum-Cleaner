
import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration

from launch_ros.actions import Node, SetParameter
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():

    pkg = get_package_share_directory('smart_vacuum_gazebo')
    gz_pkg = get_package_share_directory('ros_gz_sim')
    hw1_pkg = get_package_share_directory('smart_vacuum')

    world = os.path.join(pkg, 'worlds', 'empty.world.sdf')
    model = os.path.join(pkg, 'urdf', 'vacuum.urdf.xacro')
    bridge_config = os.path.join(pkg, 'config', 'bridge.yaml')
    rviz_config = os.path.join(pkg, 'rviz', 'vacuum.rviz')

    use_camera = LaunchConfiguration('use_camera')
    use_rviz = LaunchConfiguration('rviz')
    use_teleop = LaunchConfiguration('teleop')
    use_hw1 = LaunchConfiguration('hw1')
    speed = LaunchConfiguration('speed')
    turn = LaunchConfiguration('turn')

    robot_description = ParameterValue(
        Command(['xacro ', model, ' use_camera:=', use_camera]),
        value_type=str
    )

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gz_pkg, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={
            'gz_args': ['-r ', world]
        }.items()
    )

    state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': True
        }],
        output='screen'
    )

    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-world', 'empty',
            '-name', 'vacuum_robot',
            '-topic', '/robot_description',
            '-x', '10',
            '-y', '-5',
            '-z', '0.5'
        ],
        output='screen'
    )

    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        parameters=[{
            'config_file': bridge_config,
            'use_sim_time': True
        }],
        output='screen'
    )

    odom_tf = Node(
        package='smart_vacuum_gazebo',
        executable='odom_tf_broadcaster',
        parameters=[{'use_sim_time': True}],
        output='screen'
    )

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', rviz_config],
        parameters=[{'use_sim_time': True}],
        condition=IfCondition(use_rviz),
        output='screen'
    )

    teleop_node = Node(
        package='teleop_twist_keyboard',
        executable='teleop_twist_keyboard',
        name='keyboard_teleop',
        prefix='xterm -e',
        parameters=[{
            'speed': ParameterValue(speed, value_type=float),
            'turn': ParameterValue(turn, value_type=float)
        }],
        condition=IfCondition(use_teleop),
        output='screen'
    )

    homework1 = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(hw1_pkg, 'launch', 'vacuum.launch.py')
        ),
        condition=IfCondition(use_hw1)
    )

    return LaunchDescription([
        DeclareLaunchArgument('use_camera', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='true'),
        DeclareLaunchArgument('teleop', default_value='true'),
        DeclareLaunchArgument('hw1', default_value='true'),
        DeclareLaunchArgument('speed', default_value='0.2'),
        DeclareLaunchArgument('turn', default_value='0.8'),

        SetParameter(name="use_sim_time", value=True),
        gazebo,
        state_publisher,
        spawn_robot,
        bridge,
        odom_tf,
        rviz_node,
        teleop_node,
        homework1
    ])
