import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, NotSubstitution
from launch_ros.actions import Node, ComposableNodeContainer, LoadComposableNodes
from launch_ros.descriptions import ComposableNode
from ros_gz_bridge.actions import RosGzBridge
from ros_gz_sim.actions import GzServer

def generate_launch_description():
    this_pkg = get_package_share_directory('omuni_pkg')
    ros_gz_sim_share = get_package_share_directory('ros_gz_sim')
    gz_spawn_model_launch_source = os.path.join(ros_gz_sim_share, "launch", "gz_spawn_model.launch.py")
    model_path = os.path.join(this_pkg,'description','omuni_bot_description.sdf')
    world_path = os.path.join(this_pkg,'world','my_world.sdf.xml')
    config_path = os.path.join(this_pkg,'config')

    arges = [
        DeclareLaunchArgument(name='use_sim_time',default_value='true',description='Flag to enable use_sim_time'),
        DeclareLaunchArgument(name='model', default_value=model_path, description='Absolute path to robot model file'),
        DeclareLaunchArgument(name='world',default_value=world_path,description='Absolute path to world model file'),
        DeclareLaunchArgument(name='rvizconfig', default_value=os.path.join(config_path,'config.rviz'), description='Absolute path to rviz config file'),
        DeclareLaunchArgument(name='bridgeconfig',default_value=os.path.join(config_path,'bridge_config.yaml'),description='Absolute path to bridge config file')
    ]

    gz_server = GzServer(
        world_sdf_file=LaunchConfiguration('world'),
        container_name='ros_gz_container',
        create_own_container='True',
        use_composition='True',
    )

    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': Command(['xacro ', LaunchConfiguration('model')])}, {'use_sim_time': LaunchConfiguration('use_sim_time')}]
    )

    spawn_entity = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(gz_spawn_model_launch_source),
        launch_arguments={
            'world': 'my_world',
            'topic': '/robot_description',
            'entity_name': 'omuni_bot',
            'z': '0.65',
        }.items(),
    )

    ros_gz_bridge = RosGzBridge(
        bridge_name='ros_gz_bridge',
        config_file=LaunchConfiguration('bridgeconfig'),
        container_name='ros_gz_container',
        create_own_container='False',
        use_composition='True',
    )

    moter_bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        name="moter_bridge",
        parameters=[
            {
                "use_sim_time": LaunchConfiguration('use_sim_time'),
                "override_timestamps_with_wall_time": NotSubstitution(LaunchConfiguration('use_sim_time')),
            }
        ],
        arguments=[
            "/whl_lf_v@std_msgs/msg/Float64@gz.msgs.Double",
            "/whl_rf_v@std_msgs/msg/Float64@gz.msgs.Double",
            "/whl_lb_v@std_msgs/msg/Float64@gz.msgs.Double",
            "/whl_rb_v@std_msgs/msg/Float64@gz.msgs.Double",
        ]
    )

    running_container = ComposableNodeContainer(
        name='my_container',
        namespace='',
        package='rclcpp_components',
        executable='component_container_mt',
        composable_node_descriptions=[],
        output='screen'
    )

    load_nodes = LoadComposableNodes(
        target_container='my_container',
        composable_node_descriptions=[
            ComposableNode(
                package='omuni_pkg',
                plugin='omuni_control::OmuniControl',
                name='omuni_whl_node',
                extra_arguments=[{'use_intra_process_comms': True}],
            ),
        ]
    )

    return LaunchDescription(arges + [
        ExecuteProcess(cmd=['gz', 'sim', '-g'], output='screen'),
        gz_server,
        robot_state_publisher_node,
        spawn_entity,
        ros_gz_bridge,
        moter_bridge,
        running_container,
        load_nodes,
    ])