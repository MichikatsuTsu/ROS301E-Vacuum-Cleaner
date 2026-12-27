
#include <memory>

#include "rclcpp/rclcpp.hpp"
#include "nav_msgs/msg/odometry.hpp"
#include "geometry_msgs/msg/transform_stamped.hpp"
#include "tf2_ros/transform_broadcaster.h"

class OdomTFBroadcaster : public rclcpp::Node
{
public:
    OdomTFBroadcaster() : Node("odom_tf_broadcaster")
    {
        tf_broadcaster_ =
            std::make_unique<tf2_ros::TransformBroadcaster>(*this);

        odom_subscriber_ =
            this->create_subscription<nav_msgs::msg::Odometry>(
                "/odom",
                10,
                [this](nav_msgs::msg::Odometry::SharedPtr msg)
                {
                    odom_callback(msg);
                }
            );

        RCLCPP_INFO(this->get_logger(),
                    "Odometry TF broadcaster started");
    }

private:
    void odom_callback(
        const nav_msgs::msg::Odometry::SharedPtr msg)
    {
        geometry_msgs::msg::TransformStamped transform;

        transform.header.stamp = msg->header.stamp;
        transform.header.frame_id = "odom";
        transform.child_frame_id = "base_footprint";

        transform.transform.translation.x =
            msg->pose.pose.position.x;

        transform.transform.translation.y =
            msg->pose.pose.position.y;

        transform.transform.translation.z =
            msg->pose.pose.position.z;

        transform.transform.rotation =
            msg->pose.pose.orientation;

        tf_broadcaster_->sendTransform(transform);
    }

    rclcpp::Subscription<nav_msgs::msg::Odometry>::SharedPtr
        odom_subscriber_;

    std::unique_ptr<tf2_ros::TransformBroadcaster>
        tf_broadcaster_;
};

int main(int argc, char **argv)
{
    rclcpp::init(argc, argv);

    auto node = std::make_shared<OdomTFBroadcaster>();

    rclcpp::spin(node);

    rclcpp::shutdown();
    return 0;
}
