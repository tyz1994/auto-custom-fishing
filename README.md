# Minecraft 自动钓鱼程序

一个高效的 Minecraft 自动钓鱼程序，特别针对服务器中的 custom fishing 插件。程序使用计算机视觉技术自动识别钓鱼小游戏，并基于指针移动速度进行智能预判，实现高成功率的自动钓鱼。

![示例截图](game_example.png)
(仅针对上面图像显示的带绿色区域进度条的钓鱼小游戏)
## 特性

- 智能预判：基于指针移动速度动态预测最佳点击时机
- 动态反应时间：根据实际帧处理时间自动调整反应时间
- 高性能：优化后的处理速度达到 30+ FPS，远超实时要求
- 高准确率：预判成功率 80% 以上
- 自动配置：自动创建配置文件，支持自定义参数
- 跨平台：支持 macOS 和 Windows （目前仅在macos上测试使用过）

## 已实现功能

### 核心功能
- 屏幕捕获：使用 mss 库高效捕获屏幕图像
- 游戏状态识别：检测钓鱼小游戏界面
- 进度条定位：自动识别进度条位置
- 指针定位：多尺度模板匹配，支持指针缩放
- 绿色区域检测：HSV 颜色空间识别绿色区域
- 智能预判：基于指针速度预测点击时机
- 输入模拟：使用 pynput 库模拟鼠标操作
- 配置管理：自动创建和加载配置文件

### 性能优化
- 减少模板匹配缩放比例（15 → 7）
- 缩小指针搜索区域（只在进度条附近）
- 缓存进度条位置，避免重复计算
- 优化屏幕捕获转换链
- 删除冗余的 debug 日志

## 安装

### 系统要求
- Python 3.8+
- macOS 或 Windows 操作系统
- 辅助功能权限（macOS）

### 安装依赖

```bash
pip install -r requirements.txt
```

### macOS 权限设置

macOS 需要授予辅助功能权限：

1. 系统偏好设置 → 安全性与隐私 → 辅助功能
2. 添加终端或 Python 应用
3. 勾选"辅助功能"权限

## 配置

程序会自动创建 `config.ini` 配置文件，主要配置项如下：

```ini
[Screen]
monitor = 1              # 显示器编号
region = 0,0,1920,1080  # 屏幕捕获区域

[ImageProcessing]
threshold = 0.8           # 模板匹配阈值
green_low = 35,50,50     # 绿色下限
green_high = 85,255,255   # 绿色上限

[Input]
click_delay = 0.1          # 点击延迟
random_delay = 0.05        # 随机延迟范围

[Prediction]
reaction_time = 0.23       # 基础反应时间（秒）
pointer_history_size = 5    # 指针位置历史记录大小
min_velocity = 10          # 最小速度阈值（像素/秒）
max_velocity = 2000        # 最大速度阈值（像素/秒）
safety_factor = 1.5        # 安全系数，用于动态调整反应时间
```

### 参数调整建议

- **reaction_time**：如果点击太早，减小此值；如果点击太晚，增大此值
- **safety_factor**：控制帧处理时间对反应时间的影响程度
- **min_velocity / max_velocity**：过滤异常速度值

## 使用

### 基本使用

```bash
python main.py
```

### 性能测试

```bash
python test_performance.py
```

## 项目结构

```
autofishing/
├── main.py                      # 主程序入口
├── screen_monitor.py             # 屏幕监控模块
├── game_state_detector.py        # 游戏状态检测模块
├── input_controller.py          # 输入控制模块
├── config_manager.py           # 配置管理模块
├── config.ini                  # 配置文件
├── pointer_template.png        # 指针模板
├── requirements.txt             # 依赖列表
└── test_performance.py         # 性能测试脚本
```

## 注意事项

1. **权限问题**：macOS 需要授予辅助功能权限才能模拟输入
2. **防检测**：程序已添加随机延迟，模拟人类操作
3. **性能优化**：只捕获必要的屏幕区域，减少资源占用
4. **兼容性**：需要根据实际游戏界面调整参数

## 技术栈

- **屏幕捕获**：mss
- **图像处理**：OpenCV (cv2)
- **输入模拟**：pynput
- **数值计算**：NumPy
- **配置管理**：configparser

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

## 更新日志

### v1.0.0 (2026-02-22)
- 实现智能预判功能
- 动态反应时间机制
- 代码整理和优化
