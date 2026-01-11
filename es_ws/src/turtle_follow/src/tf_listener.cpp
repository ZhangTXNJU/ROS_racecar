#include <chrono>
#include <memory>
#include "rclcpp/rclcpp.hpp"
#include "geometry_msgs/msg/twist.hpp"
#include "tf2_ros/buffer.h"
#include "tf2_ros/transform_listener.h"
#include "geometry_msgs/msg/transform_stamped.hpp"

using namespace std::chrono_literals;

class TurtleFollower : public rclcpp::Node
{
public:
    TurtleFollower() : Node("turtle_tf_listener")
    {
        buffer_ = std::make_unique<tf2_ros::Buffer>(this->get_clock());
        listener_ = std::make_shared<tf2_ros::TransformListener>(*buffer_);

        vel_pub_ = this->create_publisher<geometry_msgs::msg::Twist>("/turtle2/cmd_vel", 10);

        timer_ = this->create_wall_timer(
            100ms, std::bind(&TurtleFollower::follow, this));
    }

private:
    void follow()
    {
        geometry_msgs::msg::TransformStamped transform;

        try
        {
            transform = buffer_->lookupTransform("turtle2", "turtle1", tf2::TimePointZero);
        }
        catch (tf2::TransformException &ex)
        {
            RCLCPP_WARN(this->get_logger(), "TF failed: %s", ex.what());
            return;
        }

        auto msg = geometry_msgs::msg::Twist();

        double dx = transform.transform.translation.x;
        double dy = transform.transform.translation.y;

        // 跟随逻辑
        msg.linear.x = 1.0 * std::sqrt(dx * dx + dy * dy);
        msg.angular.z = 2.0 * std::atan2(dy, dx);

        vel_pub_->publish(msg);
    }

    std::shared_ptr<tf2_ros::TransformListener> listener_;
    std::unique_ptr<tf2_ros::Buffer> buffer_;
    rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr vel_pub_;
    rclcpp::TimerBase::SharedPtr timer_;
};

int main(int argc, char *argv[])
{
    rclcpp::init(argc, argv);
    rclcpp::spin(std::make_shared<TurtleFollower>());
    rclcpp::shutdown();
    return 0;
}
