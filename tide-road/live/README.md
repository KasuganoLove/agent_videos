# 画中游的实时渲染程序

[放映版下载与操作](../../docs/player.md) · [构建准备](../README.md) · [性能实测](../../docs/benchmark.md)

以下命令从仓库根目录运行，使用已配置好的 Python 虚拟环境。

## 两条路径

浏览器执行 WebGL 2。编译器调用影片的场景构造函数收集网格，剔除未用顶点，记录节点在快门前、中、后的变换。姿势、投影矩阵、光源与可见属性按帧索引。只保留随时间变化的通道，合并整段数值相同或符号相反的轨迹。根据采样间距预测变化量，再按字节平面压缩整数差值。浏览器解压模型和动作，恢复浮点数，建立顶点缓冲和关节纹理。阴影、倒影、背景、角色材质、墨线、光晕、示波器余辉和换景都在 GPU 上现场绘制。相机绕焦点旋转时会重建透视投影、逆投影和水面反射矩阵。选幕小图从启动时的实时画布生成。

Windows 版用 GLFW 建立 WGL 窗口。载入时直接调用 Python 原场景生成器，保留所有世界的几何和骨架，在显存中准备原片的题字、窗口图形和展墙纹理。示波器额外缓存当前与三个历史时刻的关节数据。[engine.py](engine.py) 使用原片的 OpenGL 程序以及 [resolve.comp](../film/resolve.comp) 生成 10 位 P010。放映控制层与影片渲染分离，改变窗口大小不会改变内部渲染分辨率。

图像资源仅用于题字、场景内界面、结尾展墙与桌面程序启动封面。输入声音是混音母带与纯配乐，HTML 使用 Web Audio，桌面程序从 48 kHz 采样位置计时。

## 构建

已验证的构建环境为 Windows x64、Python 3.12、OpenGL 4.3 以上和 FFmpeg。先在本地虚拟环境安装 [requirements-windows.txt](../requirements-windows.txt)，其中包含 GLFW 和 PyInstaller。海报、标题及音频的首次构建依赖见[影片说明](../README.md)。

```powershell
python "./tide-road/live/build.py" web
python "./tide-road/live/build.py" native
```

使用 `all` 生成两个版本。若已有完整缓存，仅调整放映器界面时可传 `--reuse`。临时模型、几何包、音轨、动作数组和打包文件在 codex_tmp/live63 下，原制作缓存位于 codex_tmp/atlas63。生成实时版无需读取完整的 MP4。重建时会更新同名输出。

## 验证

浏览器测试需要 Node.js 20+、本机 Chrome 和 Puppeteer Core。在仓库根目录运行 npm ci 安装测试依赖。Chrome 在非标准目录时请设置 CHROME_PATH。命令包含一次完整播放，约需 4 分 41 秒。第一条检查控制和视角，第二条记录每一帧实际提交的编号、时刻和音频时钟差，第三条检查全片所有时间点的独立绘制吞吐量。

```powershell
node "./tide-road/live/tests/operate.mjs" controls
node "./tide-road/live/tests/project.mjs" play
node "./tide-road/live/tests/perf.mjs" rate --final --adapt
node "./tide-road/live/tests/lossless.mjs"
```

参考路径调用原片的 Movie 和 Shutter，以原始 192° 快门、4 倍多重采样和 16 个时间采样写出每帧编码前的 SHA-256 摘要。另保留 51 帧原始 P010 数据用于逐字节比较。最后一步有意绕过编码与解码，检验显卡算出的图像。测试和性能测量应分开进行。

```powershell
python "./tide-road/live/build.py" reference
python "./tide-road/live/tests/binary.py" --publish
python "./tide-road/live/tests/binary.py" --publish --all
```

全帧参照和核对分别执行 269,568 次快门采样。比较对象为相同机位、时间、标题开关和角色可见性下的 P010 数据，不包含播放器按钮、屏幕缩放或操作系统颜色管理。完整比较的汇总保存在 codex_tmp/live63/packed-reel.json。构建结束后还可以运行 `python "./tide-road/live/tests/all_traces.py"` 核对示波器的四个时间层。

下列命令对照 WebGL 自动模式与 16 次采样模式的 4K 图像。分析程序从每个 4 × 4 区域取一个分层样点，比较 51 个时刻各 384,000 个位置的 BT.709 亮度。请先运行下方的 raw 命令生成参考帧。若还需对照压缩成片，请先生成 4K60 影片并运行 proof.py print。放映时不需要该文件。

```powershell
python "./tide-road/live/proof.py" raw
node "./tide-road/live/tests/compare.mjs" webcheck 0,16 --all --final
python "./tide-road/live/difference.py" webcheck:0 webcheck:16 --details
```
