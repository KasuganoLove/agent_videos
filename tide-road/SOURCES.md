# 素材说明

## 画面与文字

《归潮公路 · 画中游》沿用本项目《归潮公路》的原创骑行动作、海岸故事、乐曲主题和部分制作程序。二十个时代的背景、角色变体、过框、新闻发布会、图形、界面和音效均在本项目制作。海报把同一个三维姿势分别按宋画、埃及壁画和星夜三套笔法渲染。各幕根据美术史主题独立构图，没有取用参考仓库的成片、渲染帧、封面或音轨。

图符是为本片设计的图谜，年代用作艺术题材的近似标记。片中的章节、新闻席、街机、聊天窗口和短视频均为虚构情境。默片幕采用新建的楼梯与影子。全部画面由项目代码生成。

片名、印章、中英文字幕和工作接触表在 Windows 上用本机字体栅格化。依赖包括华文行楷、华文中宋、华文楷体、Times New Roman 和 Consolas。项目不附带字体文件。

## 原声

配乐旋律、和声、节奏与编配保存在 [总谱](music/score.py)、[插曲](music/interludes.py)、[音色合成](music/synth.py) 和 [磁带](music/cassette.py) 中。管弦乐器单音和部分打击乐来自 Versilian Studios 的 [VSCO 2 Community Edition](https://versilian-studios.com/vsco-community/)，上游发布为 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。本片使用这些单音演奏原创总谱。无词合唱、电子乐段、街机与消息提示音、风浪、链条和车铃由程序合成。

下载目录固定在 [VSCO-2-CE 提交 440300901dfe9275fd84e0b7763af1f8443ae62e](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e)。[music/instruments.py](music/instruments.py) 选择 248 个声音文件，首次下载时根据 Git 对象标识校验文件。[固定的选样清单](music/vsco-selection.json) 记录每个单音的路径、大小及 Git 对象标识。首次构建时下载约 390 MB。以后会重新校验本地缓存。

## 运行工具

图像渲染、音频合成和压制使用 [requirements.txt](requirements.txt) 中列出的 Python 包以及另行安装的 FFmpeg。使用的编码器为 NVENC HEVC、AAC 与 FLAC。

[实时放映版](../docs/player.md) 现场绘制画面，运行时无需 FFmpeg 或 MP4。若另行执行离线电影制作流程，produce.py room 会生成一个读取同目录 4K60 影片的放映页。

[MIT 源码许可](../LICENSE) · [媒体使用范围](../MEDIA.md) · [Windows 运行库声明](../docs/third-party.txt)
