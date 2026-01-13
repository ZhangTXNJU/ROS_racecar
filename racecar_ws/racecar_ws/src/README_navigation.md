# 导航系统使用指南

## 🎯 **创建的Launch文件说明**

### **1. racecar_spurs_final_navigation.launch**
**用途**: 使用你保存的 spurs_final_map.yaml 进行导航
**特点**: 专为你的地图优化，包含正确的初始位置设置

```bash
# 启动命令
roslaunch racecar_gazebo racecar_spurs_final_navigation.launch
```

### **2. racecar_navigation.launch (灵活版)**
**用途**: 可以通过参数指定地图文件，适合不同场景使用
**特点**: 参数化设计，更灵活

```bash
# 使用默认参数 (spurs_final_map)
roslaunch racecar_gazebo racecar_navigation.launch

# 指定不同地图
roslaunch racecar_gazebo racecar_navigation.launch map_file:=map_runway.yaml world_name:=racecar_runway

# 指定初始位置
roslaunch racecar_gazebo racecar_navigation.launch x_pos:=5.0 y_pos:=5.0
```

### **3. racecar_spurs_navigation.launch (已更新)**
**用途**: 原有的spurs导航文件，现已更新使用 spurs_final_map.yaml
**特点**: 与原项目结构保持一致

---

## 🔄 **Launch文件对比**

| 文件名 | 地图文件 | 世界文件 | 灵活性 | 适用场景 |
|--------|----------|----------|--------|----------|
| `racecar_runway_navigation.launch` | map_runway.yaml | racecar_runway | 固定 | 原项目跑道导航 |
| `racecar_spurs_navigation.launch` | spurs_final_map.yaml | square_spurs | 固定 | spurs地图导航 |
| `racecar_spurs_final_navigation.launch` | spurs_final_map.yaml | square_spurs | 固定 | spurs地图导航(优化版) |
| `racecar_navigation.launch` | 可指定 | 可指定 | 高 | 通用导航 |

---

## 🚀 **使用方法**

### **基本导航测试**

```bash
cd ~/f1tenth_project/racecar_ws/racecar_ws
source devel/setup.bash

# 推荐使用这个启动你的地图导航
roslaunch racecar_gazebo racecar_spurs_final_navigation.launch
```

### **在RViz中设置导航目标**

1. 等待Gazebo和RViz启动完成
2. 在RViz工具栏选择 **"2D Nav Goal"** 工具 (箭头图标)
3. 在地图上点击并拖动设置目标位置和朝向
4. 小车将自动规划路径并导航到目标

### **验证导航状态**

```bash
# 检查导航状态
rostopic echo /move_base/status

# 查看规划的路径
rostopic echo /move_base/global_plan | head -5

# 检查控制命令
rostopic echo /vesc/low_level/ackermann_cmd_mux/output
```

---

## 📋 **参数说明**

### **racecar_navigation.launch 参数**

- `world_name`: 世界文件名 (默认: square_spurs)
- `map_file`: 地图文件名 (默认: spurs_final_map.yaml)
- `x_pos`: 初始X位置 (默认: 0.0)
- `y_pos`: 初始Y位置 (默认: 0.0)
- `z_pos`: 初始Z位置 (默认: 0.0)

### **使用示例**

```bash
# 测试不同的地图
roslaunch racecar_gazebo racecar_navigation.launch map_file:=spurs_optimized_map.yaml

# 使用跑道环境
roslaunch racecar_gazebo racecar_navigation.launch world_name:=racecar_runway map_file:=map_runway.yaml

# 指定初始位置
roslaunch racecar_gazebo racecar_navigation.launch x_pos:=10.0 y_pos:=10.0
```

---

## 🔧 **故障排除**

### **地图不显示**
```bash
# 检查地图文件是否存在
ls -la src/racecar_gazebo/map/spurs_final_map.*

# 检查地图服务器状态
rosnode list | grep map_server
```

### **小车不动**
```bash
# 检查move_base状态
rostopic echo /move_base/status

# 查看是否有规划失败
rostopic echo /move_base/global_plan
```

### **RViz无响应**
```bash
# 重启RViz
rosrun rviz rviz -d $(find racecar_gazebo)/config/racecar_rviz.rviz
```

---

## 📝 **注意事项**

1. **地图文件**: 确保地图文件在 `src/racecar_gazebo/map/` 目录下
2. **世界文件**: 确保对应的world文件存在于 `src/racecar_gazebo/worlds/` 目录
3. **初始位置**: 根据地图原点调整初始位置参数
4. **清理进程**: 测试前先清理旧的ROS进程

---

## 🎯 **推荐工作流程**

1. **建图阶段**: 使用SLAM创建高质量地图
2. **保存地图**: `rosrun map_server map_saver -f spurs_final_map`
3. **导航测试**: `roslaunch racecar_gazebo racecar_spurs_final_navigation.launch`
4. **目标设置**: 在RViz中使用2D Nav Goal工具
5. **性能评估**: 检查导航精度和稳定性
