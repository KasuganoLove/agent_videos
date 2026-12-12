# 归潮公路 · 画中游

**The Tide Road** · 一只鹈鹕，一辆自行车，二十种画风。

[下载实时版](https://github.com/KasuganoLove/agent_videos/releases/tag/tide-road-v1.0.0)　·　[操作与选幕](docs/player.md)　·　[从源码构建](tide-road/README.md)　·　[性能实测](docs/benchmark.md)　·　[English](#english)

![同一只骑车的鹈鹕从宋画山水穿过埃及壁画，骑进旋转的星空](docs/images/poster.jpg)

> 人类画下第一只骑车的鹈鹕时，离自行车的发明，还早了几千年。

这是一部可以暂停、转动相机、走进画里看的三维动画。穿过画框时，车轮先碰到下一幅画。石壁上的赭色变成墨线，皮影的镂空变成木版套色，默片楼梯上的影子在原处亮成绿色的示波器光迹。鹈鹕、车和路一起换画风。

全长 **4 分 40.8 秒**，共 26 章，包含 20 个艺术时代。画布为 **3840 × 1600**，宽高比 2.40∶1，时间线每秒 60 帧。两个放映版都可以离线运行，无需 MP4。

## 先挑一个放映版

| 下载 | 适合做什么 | 运行条件 |
| --- | --- | --- |
| [单文件 HTML · 399 MB](https://github.com/KasuganoLove/agent_videos/releases/download/tide-road-v1.0.0/The-Tide-Road-WebGL.html) | 流畅看完全片，选幕、转镜、看换景 | 保存到磁盘，用启用硬件加速的桌面 Chrome 打开，等待场景载入后点播放 |
| [Windows x64 · 270 MB](https://github.com/KasuganoLove/agent_videos/releases/download/tide-road-v1.0.0/The-Tide-Road-Windows-x64.exe) | 逐帧看原采样和运动模糊 | 64 位 Windows、支持 OpenGL 4.3 的显卡。首次启动需要展开资源并搭建场景 |

上面两个文件各自独立。GitHub 的 **Download ZIP** 提供源代码。Windows 程序未经代码签名，下载后可先[核对 SHA-256](docs/SHA256SUMS.txt)，也可[自行编译](tide-road/README.md)。

### 推荐先看这三个镜头

在 HTML 版点「选幕 → 换景」，勾选「停在这一帧」。按 `G` 重播过框，按 `,` 和 `.` 逐帧前后看。

| 时刻 | 画面 | 可以试试 |
| --- | --- | --- |
| 00:52.800 | 唐代白描 → 宋代山水 | 看前轮、羽毛和飘带各自在何时沾上墨色 |
| 02:52.800 | 默片 → 示波器 | 向前退一帧，比较墙上的影子与第一束绿光 |
| 03:33.600 | 竖屏短视频 → 代码美学 | 对照编辑器中的 SVG 路径与正在成形的车架 |

![二十幕剧照，按旅程顺序排列，点击查看大图](docs/images/twenty-scenes.jpg)

## 它怎样在本机画出来

- [电影场景](tide-road/film/)共用一套骑行动作、镜头和时间线。每个时代有自己的几何、造型与着色。你可以从[章节表](tide-road/film/story.py)、[自行车](tide-road/film/bicycle.py)和[过框着色器](tide-road/film/gate.frag)读起。
- [浏览器版](tide-road/live/README.md)把网格、动作轨迹、纹理和音轨装入一个 HTML。WebGL 2 根据当前时刻重新算出角色姿势、光影和镜头。按 `V` 转镜，`H` 隐藏主角，`0` 回到原机位。
- [Windows 版](tide-road/live/engine.py)直接运行制作成片的 OpenGL 渲染程序。按 `1` 看实时模式，`2` 看 16 次原采样，`3` 按顺序审片。
- [原声](tide-road/music/)由程序编排、合成和混音，使用 CC0 乐器单音。两版都内置音轨。标题、场景界面和片尾展墙用到了静态纹理。

**流畅度与像素对照分开测量。** 从 GitHub 下载 HTML，在 RTX 4090 上单独离线放映，实测平均 59.89 FPS，跳过 23 帧。Windows 首发版和从源码重建的程序都通过了全部 16,848 帧的核对。在原机位、16 次快门采样下，每帧都与编码前的 10 位 P010 图像摘要匹配。这种采样方式在测试机上无法持续达到 60 FPS。[实测条件、误差和局限](docs/benchmark.md)

## 源码与素材

原创程序和说明文字采用 [MIT](LICENSE)。影片、剧照、海报、配乐和放映包中的媒体单独说明，见[媒体使用范围](MEDIA.md)。第三方组件沿用各自的许可，见[素材来源](tide-road/SOURCES.md)和[运行库声明](docs/third-party.txt)。

## English

**The Tide Road** is a real-time, interactive 3D short about a pelican cycling through twenty art styles. The rider changes medium as it crosses each frame. Both [standalone downloads](https://github.com/KasuganoLove/agent_videos/releases/tag/tide-road-v1.0.0) run offline without a video file. Open the HTML in desktop Chrome with hardware acceleration, or use Windows x64 with OpenGL 4.3 for the original 16-sample rendering path. Press Space to pause, comma or period to step, and 0 to reset the camera. [Build instructions](tide-road/README.md) · [MIT source](LICENSE) · [Media terms](MEDIA.md#english-summary)
