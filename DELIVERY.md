# DELIVERY · #23330 MANTA 民用非功能性外观摆件

## 本次 Colab T4 交付

静态外观展示；不含动力、导航、飞行或控制功能。核心对象、材质、未应用修改器保留。

- 原生文件：[可编辑 Blender 工程](Reference/Manta.blend)。Blender 4.5.3 LTS；GPU 渲染真实使用 Tesla T4（驱动 580.82.07），不是本机 CPU 预览。
- [复验说明](README.md)、[来源与授权](Rights.md)、[原题](Original.md)、[可复现 Notebook](23330-Replay.ipynb)。Reproduce / Verify 目录包含对应真实渲染包的源代码和检查脚本。
- [原始结构/渲染回执](Delivery.json)，[SHA 与图像尺寸回执](Receipt.json)，[复验汇总](Verified.json)，[GPU 设备日志](Evidence/stills-device.json)，[GPU 原始采样](Evidence/run/finish-gpu.csv)。
- 对应原私人归档 ZIP SHA-256：86298a33e2eb34b60924bfa57117ad6f1a76d52bd7673d0ea7fdd1d9771bf475；工程原件 SHA-256：8d523e8924b56cde942cf60ce301701f8698222dc0a921211cdee229dd4a770d。清单 25 文件全部独立重新读取 SHA-256 和字节数核对匹配。
- 实际采样 194，GPU 峰值利用率 99%。经视觉亲验放行整理发布；不代表平台已提交、买方验收或回款。

## 正式渲染截图

- [01-Cover.png](Evidence/01-Cover.png)
- [02-Plan.png](Evidence/02-Plan.png)
- [03-Trim.png](Evidence/03-Trim.png)

## 复现与边界

使用合法安装的 Blender 4.5.3 LTS 打开原生工程。不应用修改器，静态场景可直接切换相机；动态项目从第1帧顺序播放，不直接跳转末帧。阅读复验说明中的完整条件。另可用所附 Notebook 在具备 T4 的授权环境复跑，按所需正常资源运行。所有原图和原生工程字节不改；保留公开候选原始 GPU/验证日志。

本次公开发布对文本、Notebook、渲染图元数据及解压后的 Blender 二进制字符串执行密钥、个人标识及本机路径扫描；未发现高置信命中。图像 File 元数据为 Colab 临时运行目录（不含个人 Windows 路径或身份），保留以证明来源。编译/运行资源并非本仓可转授权；请按来源授权说明使用。
