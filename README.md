# BCM20730 Bluetooth Remote Firmware Fix (PIN 168186 Issue)

## 项目简介 (Introduction)
本项目致力于解决基于 **Broadcom BCM20730 (CYW20730)** 芯片的蓝牙遥控器/键盘设备的连接兼容性问题。

主要针对一款带触摸板的蓝牙遥控设备（见 `Docs/device.jpg`），该设备出厂固件强制要求输入固定的 PIN 码 **168186**。这种机制导致在现代设备（如 iOS 设备、三星手机等）上无法弹出配对框或连接失败。

通过逆向分析固件并修改 EEPROM 配置位，我们成功实现了 **"Just Works" (免 PIN 码)** 模式，彻底解决了连接问题，同时完美保留了键盘和触摸板的完整功能。

## 适用设备与问题 (Target Device & Issue)
*   **芯片型号**: Broadcom/Cypress BCM20730 / CYW20730
*   **存储介质**: 外部 I2C EEPROM (通常为 TSSOP-8 封装，如 24C64, 24C128 等)
*   **原始故障**: 
    *   连接时强制要求 PIN 码 `168186`。
    *   iOS、三星及部分现代 Android 系统无法弹出输入框，导致无法配对。

## 解决方案 (The Solution)
我们修改了固件中关于 **设备类型 (Class of Device / HID Descriptor)** 的配置位。
通过将设备识别逻辑更改，强制蓝牙协议栈进入 **"Just Works"** 模式，从而跳过 PIN 码验证环节。

*   **修改前**: 需要输入 PIN `168186`。
*   **修改后**: 无需 PIN，搜索到设备后点击即可直接连接，功能不受影响。

## 硬件操作指南 (Hardware Guide)

### 1. 准备工具
*   **CH341A 编程器** (或任何支持 24Cxx 系列的 I2C 编程器)。
*   **焊接工具**: 烙铁、细导线 (用于飞线)。
*   **写保护解除**: 必须将 EEPROM 的 **WP (Write Protect)** 引脚接地才能成功写入。

### 2. 接线方式
由于 TSSOP-8 封装极小，建议直接焊接 PCB 上的测试点：
1.  找到 **VCC, GND, SDA, SCL** 四个测试点。
2.  连接至 CH341A 编程器的对应接口。
3.  确保 **WP/Clear** 脚已接地。

### 3. 刷写流程
1.  **备份**: 使用编程器读取并保存原始固件为 `original_backup.bin`。
2.  **写入**: 加载本仓库 `Firmware/BCM20730_No_PIN_Fix.bin`。
3.  **校验**: 写入后务必进行校验 (Verify) 以确保数据正确。

## 技术细节 (Technical Details)
*   **解码工具**: 固件解码参考了 [gxcreator/cyw20730-fw-hack](https://github.com/gxcreator/cyw20730-fw-hack)。
*   **关键改动点**:
    *   **Offset 0x4208**: `01` -> `04` (Service Class 修改)
    *   **Offset 0x420B**: `02` -> `03` (Minor Device Class 修改)
    *   这些改动改变了蓝牙配对时的安全能力交换（Security Capabilities），从而触发 Just Works 流程。

## 目录结构 (File Structure)
*   `/Firmware`: 包含原始备份和修复后的免 PIN 固件。
*   `/Tools`: 包含用于分析和解码的 Python 脚本。
*   `/Docs`: 包含设备实物图、BCM20730 命令手册等。

## 免责声明 (Disclaimer)
刷写固件存在风险，操作不当可能导致硬件永久损坏。本项目文件仅供个人学习和技术研究，不对任何操作后果负责。

---
**致谢**: 
感谢 gxcreator 提供的固件解码思路。
感谢所有为此芯片逆向做出贡献的开发者。
"# BCM-CYW20730_PIN_Bypass" 
