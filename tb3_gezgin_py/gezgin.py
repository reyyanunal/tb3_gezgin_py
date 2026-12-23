import rclpy
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult


def main():
    rclpy.init()
    navigator = BasicNavigator(node_name='gezgin')

    # Parametreleri tanimla ve oku
    navigator.declare_parameter('hedef_x', [0.0])
    navigator.declare_parameter('hedef_y', [0.0])

    x_listesi = navigator.get_parameter('hedef_x').value
    y_listesi = navigator.get_parameter('hedef_y').value

    if len(x_listesi) != 5 or len(y_listesi) != 5:
        navigator.get_logger().error('Bes hedef tanimlanmalidir.')
        navigator.destroy_node()
        rclpy.shutdown()
        return

    # RViz2 ile belirlenen robot konumunu bekle
    while rclpy.ok() and not navigator.initial_pose_received:
        rclpy.spin_once(navigator, timeout_sec=1.0)

    navigator.waitUntilNav2Active()

    # Bes hedefe sirayla git
    for i in range(5):
        hedef = PoseStamped()

        hedef.header.frame_id = 'map'
        hedef.header.stamp = navigator.get_clock().now().to_msg()

        hedef.pose.position.x = x_listesi[i]
        hedef.pose.position.y = y_listesi[i]
        hedef.pose.orientation.w = 1.0

        if not navigator.goToPose(hedef):
            break

        while not navigator.isTaskComplete():
            pass

        if navigator.getResult() != TaskResult.SUCCEEDED:
            break

    navigator.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
