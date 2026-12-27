# PARALLAX · 视差

一部约 109 秒的三幕交互短片，取材于《英雄联盟：双城之战》。同一组碎片从两个方向看，会读出不同的话。镜头绕过拥抱的姐妹，才看见一直站在她们身后的人。

[![PARALLAX · 三幕完整循环预览，点击查看原帧率视频](docs/demo.webp)](docs/Parallax.mp4)

**[▶ 观看 20 fps 完整视频 · 1 分 49 秒](docs/Parallax.mp4)**　·　[下载 MP4（约 26 MB）](https://github.com/Gelassenheit-SEH/PARALLAX/raw/refs/heads/main/docs/Parallax.mp4)

<details>
<summary>三幕关键帧与 Blender 多角度渲染（点击图片放大）</summary>

<p align="center">
  <a href="docs/gallery/frame-10.8.webp"><img src="docs/gallery/frame-10.8.webp" width="49%" alt="门后的文字投影"></a>
  <a href="docs/gallery/frame-24.2.webp"><img src="docs/gallery/frame-24.2.webp" width="49%" alt="Powder的发明手稿"></a>
</p>

<p align="center">
  <a href="docs/gallery/frame-28.webp"><img src="docs/gallery/frame-28.webp" width="49%" alt="门外的Powder"></a>
  <a href="docs/gallery/frame-37.2.webp"><img src="docs/gallery/frame-37.2.webp" width="49%" alt="门内的爆炸"></a>
</p>

<p align="center">
  <a href="docs/gallery/frame-51.webp"><img src="docs/gallery/frame-51.webp" width="49%" alt="姐妹重逢"></a>
  <a href="docs/gallery/frame-71.8.webp"><img src="docs/gallery/frame-71.8.webp" width="49%" alt="转动视角后出现的Cait"></a>
</p>

<p align="center">
  <a href="docs/gallery/frame-76.webp"><img src="docs/gallery/frame-76.webp" width="49%" alt="碎裂的童年回忆"></a>
  <a href="docs/gallery/frame-95.8.webp"><img src="docs/gallery/frame-95.8.webp" width="49%" alt="姐妹对峙"></a>
</p>

**Blender 角色造型 · 童年、重逢与对峙**

<p align="center">
  <a href="docs/gallery/childhood.webp"><img src="docs/gallery/childhood.webp" width="24%" alt="童年的 Vi 和手捧宝石的 Powder"></a>
  <a href="docs/gallery/side.webp"><img src="docs/gallery/side.webp" width="24%" alt="姐妹侧面"></a>
  <a href="docs/gallery/red.webp"><img src="docs/gallery/red.webp" width="24%" alt="越过Jinx的肩头"></a>
  <a href="docs/gallery/confrontation.webp"><img src="docs/gallery/confrontation.webp" width="24%" alt="Vi 与 Jinx 的最终对峙"></a>
</p>

</details>

## 运行

在 Windows 上使用 Python 3.13 和支持 OpenGL 3.3 的显卡驱动。界面使用系统字体微软雅黑。已包含运行所需的模型，无需安装 Blender。

~~~powershell
git clone https://github.com/Gelassenheit-SEH/PARALLAX.git
cd PARALLAX
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
~~~

## 观看与交互

首次打开会自动播放。以下命令假定使用上面的虚拟环境。

- 片尾标题停下后，在画面上水平慢拖，让红蓝碎片重合。按 End 可直接体验。彩蛋仅在交互版触发。
- 空格暂停或回到自动运镜，R 重播。F1、F2、F3 分别从各幕开始，P 跳到信号棒前，C 跳到对峙前。
- 拖底部时间条可以跨幕定位，左右键微调 0.1 秒。H 隐藏或显示控制条。Home、End 跳到首尾。
- 在三维场景中，1 和 3 选两端视角，2 选中间视角，0 回到当前时间的自动机位。拖画面旋转，手动观察时暂停。在同一幕里拖时间条保留手选机位，空格恢复自动机位。
- 第三幕的碎片和道具段，1、2、3 分别定位童年、信号棒和宝石，横拖画面往返观察分解和重组。滚轮在第三幕平台缩放，在其他段落微调时间。
- `python main.py --preview` 输出关键帧并验证预设、拖动和往返定位。加 `--titles` 导出片头及带拖动演示的片尾，加 `--gif` 导出两段转场，加 `--movie` 用可选的 OpenCV 导出无界面视频。输出位于 `output/15_trilogy`。

## 项目结构

| 目录或文件 | 内容 |
| --- | --- |
| main.py | 窗口、三幕时间轴、交互与导出 |
| parallax/projection.py | 根据两张投影掩膜重建体素，上传实例数据 |
| parallax/unheard、rescue、promise | 三幕各自的场景、机位与 GLSL 着色器 |
| parallax/trilogy | 手稿转场、片头与片尾字形 |
| assets | 角色网格、投影掩膜、手写字体与回忆画面 |
| blender | 六份可编辑的 Blender 工程 |
| tools/blender | 角色建模与网格导出脚本，保留原实验编号以维持脚本间的引用 |

## 资产制作

直接编辑场景可打开 blender 下的工程。播放器读取 assets/models 下的 NPY 和 NPZ 文件，修改工程后需要重新导出网格。

若从脚本重建，在仓库根目录用 Blender 后台运行，例如运行第一幕角色脚本：

~~~powershell
blender -b --factory-startup --python-exit-code 1 -P tools/blender/09_facets/childhood.py
~~~

第二幕对应 10_help/company.py。第三幕先运行 13_character_study/study.py 并在命令末尾追加 -- v4，再运行 12_embrace/embrace_v4.py、14_promise/confrontation.py、14_promise/export.py。Cait 单独使用 14_promise/cait.py。

生成的工程位于 tools/output，网格写到对应脚本旁。检查结果后再复制到 blender 和 assets/models，避免直接覆盖发布版。

## 素材说明

本项目为非官方学习创作。角色、剧情、台词及回忆片段中的原片截图来自《英雄联盟：双城之战》，相关权利归原权利人所有。Nanum Pen Script 和 Reenie Beanie 的 SIL Open Font License 随字体保存在 assets/fonts。
