#include "rclcpp/rclcpp.hpp"
#include "turtlesim/srv/spawn.hpp"

int main(int argc, char **argv)
{
    rclcpp::init(argc, argv);

    auto node = rclcpp::Node::make_shared("spawn_turtle2");
    auto client = node->create_client<turtlesim::srv::Spawn>("/spawn");

    auto request = std::make_shared<turtlesim::srv::Spawn::Request>();
    request->x = 4.0;
    request->y = 2.0;
    request->theta = 0.0;
    request->name = "turtle2";

    while (!client->wait_for_service(std::chrono::seconds(1)))
    {
        RCLCPP_INFO(node->get_logger(), "Waiting for /spawn service...");
    }

    auto result = client->async_send_request(request);
    rclcpp::spin_until_future_complete(node, result);

    RCLCPP_INFO(node->get_logger(), "turtle2 spawned");

    rclcpp::shutdown();
    return 0;
}
