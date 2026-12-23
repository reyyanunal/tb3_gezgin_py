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

    # Robotun baslangic konumunun belirlenmesini bekle
    while rclpy.ok() and not navigator.initial_pose_received:
        rclpy.spin_once(navigator, timeout_sec=1.0)

    navigator.waitUntilNav2Active()

    basarili_hedef = 0

    # Bes hedefe sirayla git
    for i in range(5):
        hedef = PoseStamped()

        hedef.header.frame_id = 'map'
        hedef.header.stamp = navigator.get_clock().now().to_msg()

        hedef.pose.position.x = x_listesi[i]
        hedef.pose.position.y = y_listesi[i]
        hedef.pose.orientation.w = 1.0

        navigator.get_logger().info(
            f'Hedef {i + 1}/5: ({x_listesi[i]}, {y_listesi[i]})'
        )

        if not navigator.goToPose(hedef):
            navigator.get_logger().error(
                f'Hedef {i + 1}: BASARISIZ - Hedef kabul edilmedi.'
            )
            break

        while not navigator.isTaskComplete():
            pass

        sonuc = navigator.getResult()

        if sonuc == TaskResult.SUCCEEDED:
            basarili_hedef += 1
            navigator.get_logger().info(
                f'Hedef {i + 1}: BASARILI'
            )

        elif sonuc == TaskResult.CANCELED:
            navigator.get_logger().warn(
                f'Hedef {i + 1}: IPTAL EDILDI'
            )
            break

        elif sonuc == TaskResult.FAILED:
            navigator.get_logger().error(
                f'Hedef {i + 1}: BASARISIZ'
            )
            break

        else:
            navigator.get_logger().error(
                f'Hedef {i + 1}: BILINMEYEN SONUC'
            )
            break

    # Gorev sonucunu yazdir
    navigator.get_logger().info(
        f'Tamamlanan hedef sayisi: {basarili_hedef}/5'
    )

    if basarili_hedef == 5:
        navigator.get_logger().info(
            'Tum hedeflere basariyla ulasildi.'
        )
    else:
        navigator.get_logger().warn(
            'Navigasyon gorevi tamamlanamadi.'
        )

    navigator.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()