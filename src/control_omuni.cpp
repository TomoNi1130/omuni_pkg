#include "control_omuni.hpp"

namespace omuni_control {

OmuniControl::OmuniControl(const rclcpp::NodeOptions& options) : rclcpp::Node("omuni_node", options) {
  for (const auto& name : topic_names) whl_publishers_.push_back(this->create_publisher<std_msgs::msg::Float64>(name, 10));
  cmd_sub_ = this->create_subscription<geometry_msgs::msg::Twist>("/cmd_vel", 10, std::bind(&OmuniControl::cmd_callback, this, std::placeholders::_1));
  joy_sub_ = this->create_subscription<sensor_msgs::msg::Joy>("/joy", 10, std::bind(&OmuniControl::joy_callback, this, std::placeholders::_1));
}

void OmuniControl::cmd_callback(const geometry_msgs::msg::Twist& msg) {
  std::vector<float> rotations;
  rotations = omuni_controller(msg.linear.y, msg.linear.x, msg.angular.z);
  for (size_t i = 0; i < whl_publishers_.size(); i++) {
    std_msgs::msg::Float64 msg;
    msg.data = rotations[i];
    whl_publishers_[i]->publish(msg);
  }
}

void OmuniControl::joy_callback(const sensor_msgs::msg::Joy& msg) {
  std::vector<float> rotations;
  rotations = omuni_controller(7.0 * msg.axes[0], 7.0 * msg.axes[1], 3.0 * msg.axes[3]);
  for (size_t i = 0; i < whl_publishers_.size(); i++) {
    std_msgs::msg::Float64 msg;
    msg.data = rotations[i];
    whl_publishers_[i]->publish(msg);
  }
}

std::vector<float> OmuniControl::omuni_controller(const float x_v, const float y_v, const float& anglar_v) {  // m/s , m/s , rad/s
  std::vector<float> rotations;
  double r = hypot(x_v, y_v);
  double phi = atan2(y_v, x_v);  // rad
  for (const double& whl_yaw : whl_yaw) {
    double whl_ang_v = (1 / R) * (r * cos(phi + whl_yaw) + anglar_v);  // 雰囲気.単位とかはあってないと思ふ
    rotations.push_back(whl_ang_v);
  }
  return rotations;
}

}  // namespace omuni_control

#include <rclcpp_components/register_node_macro.hpp>

RCLCPP_COMPONENTS_REGISTER_NODE(omuni_control::OmuniControl)