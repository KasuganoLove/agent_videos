# 发行记录

[1.0.0 放映包](https://github.com/KasuganoLove/agent_videos/releases/tag/tide-road-v1.0.0) 使用首发文件。源码检出不会下载两个大型放映包。自行编译请看[构建说明](../tide-road/README.md)，无需运行本目录的工具。

[工作流](../.github/workflows/publish-tide-road.yml) 仅用于原仓库首次交付及日后核对。首发清单记录了两个文件的长度、SHA-256 和传输顺序。传输中使用的分段 Git 对象不进入主分支文件树，临时对象可能在发布后被清理。

发布程序逐段校验 Git 对象标识，拼装到临时目录，再按独立的 [SHA-256 清单](../docs/SHA256SUMS.txt) 校验全部文件。它只上传文件，不运行放映程序。GitHub 返回的附件摘要也需要匹配，随后才公开草稿。此后重跑只核对现有发行，不覆盖已发布的附件。
