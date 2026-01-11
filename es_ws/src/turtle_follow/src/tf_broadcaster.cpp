#include <memory>
#include "rclcpp/rclcpp.hpp"
#include "turtlesim/msg/pose.hpp"
#include "geometry_msgs/msg/transform_stamped.hpp"
#include "tf2_ros/transform_broadcaster.h"
#include "tf2/LinearMath/Quaternion.h"

class FramePublisher : public rclcpp::Node
{
public:
    FramePublisher() : Node("turtle_tf_broadcaster")
    {
        broadcaster_ = std::make_unique<tf2_ros::TransformBroadcaster>(*this);

        sub_t1_ = this->create_subscription<turtlesim::msg::Pose>(
            "/turtle1/pose", 10,
            std::bind(&FramePublisher::handle_t1, this, std::placeholders::_1));

        sub_t2_ = this->create_subscription<turtlesim::msg::Pose>(
            "/turtle2/pose", 10,
            std::bind(&FramePublisher::handle_t2, this, std::placeholders::_1));
    }

private:
    void handle_t1(const turtlesim::msg::Pose::SharedPtr msg)
    {
        send_transform("world", "turtle1", msg);
    }

    void handle_t2(const turtlesim::msg::Pose::SharedPtr msg)
    {
        send_transform("world", "turtle2", msg);
    }

    void send_transform(const std::string &parent, const std::string &child,
                        const turtlesim::msg::Pose::SharedPtr msg)
    {
        geometry_msgs::msg::TransformStamped t;

        t.header.stamp = this->get_clock()->now();
        t.header.frame_id = parent;
        t.child_frame_id = child;

        t.transform.translation.x = msg->x;
        t.transform.translation.y = msg->y;
        t.transform.translation.z = 0.0;

        tf2::Quaternion q;
        q.setRPY(0, 0, msg->theta);

        t.transform.rotation.x = q.x();
        t.transform.rotation.y = q.y();
        t.transform.rotation.z = q.z();
        t.transform.rotation.w = q.w();

        broadcaster_->sendTransform(t);
    }

    std::unique_ptr<tf2_ros::TransformBroadcaster> broadcaster_;
    rclcpp::Subscription<turtlesim::msg::Pose>::SharedPtr sub_t1_;
    rclcpp::Subscription<turtlesim::msg::Pose>::SharedPtr sub_t2_;
};

int main(int argc, char *argv[])
{
    rclcpp::init(argc, argv);
    rclcpp::spin(std::make_shared<FramePublisher>());
    rclcpp::shutdown();
    return 0;
}
