# 从源码构建《归潮公路 · 画中游》

[观看与快捷键](../docs/player.md)　·　[时间线](film/story.py)　·　[实时渲染与测试](live/README.md)　·　[运行数据](../docs/benchmark.md)

所有命令都在仓库根目录运行。只想看影片或转动镜头时，可以直接[下载独立放映版](https://github.com/KasuganoLove/agent_videos/releases/tag/tide-road-v1.0.0)。

## 1. 准备环境

构建测试使用 64 位 Windows、CPython 3.12、支持 OpenGL 4.3 的显卡及带 ffprobe 的 FFmpeg。把 ffmpeg 和 ffprobe 放在 PATH 中。即使只构建 HTML，生成题图和展墙时也需要可用的 OpenGL 上下文。请在有显卡驱动的桌面会话中运行。

~~~powershell
git clone https://github.com/KasuganoLove/agent_videos.git
cd agent_videos
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r tide-road/requirements-windows.txt
ffmpeg -version
ffprobe -version
~~~

[片名和题字](film/titles.py)优先查找本机的华文、方正、Garamond 等字体。缺少时会尝试系统中文和西文字体。可设置环境变量 `TIDE_FONT_DIR` 指定自己的字体目录，例如有合法使用权的字体副本。字体、驱动、浮点计算、压缩库及打包时间都会影响输出，其他环境的构建文件可能与发行包的哈希不同。

## 2. 生成放映版

~~~powershell
.\.venv\Scripts\python.exe tide-road/live/build.py all --workers 5
~~~

- 只需要一个版本时，把 `all` 换成 `web` 或 `native`。内存紧张时可降低 `--workers`。
- 首次构建会从 VSCO 2 CE [固定版本](SOURCES.md)下载 248 个 CC0 单音，约 390 MB。每个文件都按清单校验。之后会重新合成音乐和音效、生成题图与展墙、编译场景并封装。生成的两个文件可分别拷走，放映时无需联网。
- 输出在 `tide-road/实时版/`，分别是 `归潮公路·画中游-实时.html` 和 `画中游-原画放映.exe`。GitHub Release 把它们改为便于下载的英文名。`组件许可.txt` 随 Windows 版生成。
- 临时文件位于 `codex_tmp/atlas63/` 与 `codex_tmp/live63/`。构建会更新同名文件。修改配乐或题图代码后，先运行下方的 `sound` 或 `art`，并重新生成受影响的缓存。想从头重建时，可以先将两个缓存目录和上次输出移到仓库外保留。
- 已有完整编译缓存且只改放映界面时才使用 `--reuse`。浏览器版请打开生成的大 HTML，源码中的 [viewer.html](live/viewer.html) 是有待填充的模板。

## 3. 验证

浏览器回归测试使用 Node.js 20+ 和桌面 Chrome。Chrome 位于非标准目录时，请把 `CHROME_PATH` 设为可执行文件路径。生成 HTML 后执行以下命令。

~~~powershell
npm ci
npm test
npm run test:motion
npm run test:reel
~~~

前两项分别验证选幕、转镜、音轨、全屏和回放等交互，以及动作数据的无损还原。最后一项按整片时长播放并记录提交帧。原生版可以先核对 51 个时刻。两项原生测试都需要显卡，参考帧约占 940 MB。

~~~powershell
.\.venv\Scripts\python.exe tide-road/live/proof.py raw
.\.venv\Scripts\python.exe tide-road/live/tests/binary.py --publish
~~~

[完整说明](live/README.md)还包括全片 16,848 帧比对、示波器余辉回归和浏览器亮度抽样。性能测试时请单独运行播放器。

## 4. 修改镜头和声音

| 想改什么 | 从这里开始 |
| --- | --- |
| 章节、画框交接和四次跳针 | [story.py](film/story.py) 定义 26 章和电影时钟，[gate.frag](film/gate.frag) 绘制交界 |
| 摄影、骑行和造型 | [director.py](film/director.py)、[route.py](film/route.py)、[bicycle.py](film/bicycle.py)、[gallery.py](film/gallery.py) |
| 水墨、油彩和荧光屏 | [rice.glsl](film/rice.glsl)、[oil.glsl](film/oil.glsl)、[phosphor.glsl](film/phosphor.glsl) |
| 总谱、分幕乐器和磁带变速 | [score.py](music/score.py)、[interludes.py](music/interludes.py)、[cassette.py](music/cassette.py) |
| 浏览器导出、GPU 和控件 | [bake.py](live/bake.py)、[gpu.js](live/gpu.js)、[controls.js](live/controls.js) |
| Windows 放映与封装 | [engine.py](live/engine.py)、[projector.py](live/projector.py)、[freeze.py](live/freeze.py) |

## 另行生成影片

[produce.py](produce.py) 是离线制作入口。实时放映包可以直接从源码构建，不需要先压制影片。按需运行下列步骤。

~~~powershell
.\.venv\Scripts\python.exe tide-road/produce.py sound
.\.venv\Scripts\python.exe tide-road/produce.py art
.\.venv\Scripts\python.exe tide-road/produce.py proof
~~~

`sound` 制作音轨，`art` 生成海报与 SVG，`proof` 生成镜头接触表。完整离线制片使用 `produce.py all`，默认用 NVENC 编码 HEVC。追加 `--cpu` 可切换到 libx265，三维绘制仍需要 OpenGL。全片会执行大量 4K 采样并写入中间文件，请先预留空间。输出位于 `tide-road/成片/`。

[源码许可](../LICENSE)　·　[成片和素材使用范围](../MEDIA.md)　·　[第三方来源](SOURCES.md)
