#include <rclcpp/rclcpp.hpp>
#include <cstdio>
#include <cstdlib>
#include "std_msgs/msg/float64.hpp"
#include "sensor_msgs/msg/image.hpp"
#include "geometry_msgs/msg/twist.hpp"
#include "ackermann_msgs/msg/ackermann_drive.hpp"
#include "ackermann_msgs/msg/ackermann_drive_stamped.hpp"
#include <opencv2/core.hpp>
#include <opencv2/highgui.hpp>
#include <opencv2/opencv.hpp>
#include "cv_bridge/cv_bridge.h"
#include <sensor_msgs/image_encodings.hpp>
#include <sensor_msgs/msg/imu.hpp>
#include <image_transport/image_transport.hpp>
#include <trajectory_msgs/msg/joint_trajectory.hpp>

using namespace cv;
using std::placeholders::_1;

class Follower : public rclcpp::Node
{
public:
  Follower() : Node("follower_cpp")
  {
    // Initialize publisher
    cmdpub = this->create_publisher<ackermann_msgs::msg::AckermannDriveStamped>(
      "/vesc/low_level/ackermann_cmd_mux/input/teleop", 10);
      
    // Initialize subscriber
    imageSub = this->create_subscription<sensor_msgs::msg::Image>(
      "/camera/zed/rgb/image_rect_color", 10, std::bind(&Follower::image_callback, this, _1));
      
    RCLCPP_INFO(this->get_logger(), "Follower node initialized");
  }

private:
  rclcpp::Publisher<ackermann_msgs::msg::AckermannDriveStamped>::SharedPtr cmdpub;
  rclcpp::Subscription<sensor_msgs::msg::Image>::SharedPtr imageSub;

  void image_callback(const sensor_msgs::msg::Image::SharedPtr msg)
  {
    cv_bridge::CvImagePtr cv_ptr;
    try
    {
      cv_ptr = cv_bridge::toCvCopy(msg, sensor_msgs::image_encodings::BGR8);
    }
    catch (cv_bridge::Exception& e)
    {
      RCLCPP_ERROR(this->get_logger(), "cv_bridge exception: %s", e.what());
      return;
    }

    Mat hsv = cv_ptr->image.clone();
    Mat mask = cv_ptr->image.clone();
    cvtColor(cv_ptr->image, hsv, COLOR_BGR2HSV);
    double low_H = 0;
    double low_S = 0;
    double low_V = 100;
    double high_H = 180;
    double high_S = 30;
    double high_V = 255;
    inRange(hsv, Scalar(low_H, low_S, low_V), Scalar(high_H, high_S, high_V), mask);

    // Original logic was just driving blindly
    speed_contrl(0.5, 0.5);

    imshow("mask", mask);
    waitKey(3);
  }

  void speed_contrl(float speed_car, float angular_car)
  {
    ackermann_msgs::msg::AckermannDriveStamped ack;
    ack.drive.speed = speed_car;
    ack.drive.steering_angle = angular_car;
    cmdpub->publish(ack);
  }
};

int main(int argc, char** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<Follower>());
  rclcpp::shutdown();
  return 0;
}
