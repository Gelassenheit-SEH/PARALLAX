# PARALLAX · 视差

一部可以停下来、走进去、换个位置再看的四幕交互短片，取材于《英雄联盟：双城之战》。

站在门口，爆爆听见姐姐说她有很多事做不到。走进房间，绕到同一团碎片的另一侧，你才读到那句话的后半截。到最后的茶会，两把写着不同名字的椅子摆在你面前。你会带她走向哪一把？

**[▶ 打开四幕完整 Demo · 2 分 25 秒](https://github.com/Gelassenheit-SEH/PARALLAX/raw/refs/heads/main/docs/Parallax.mp4)**　·　[MP4 文件页](docs/Parallax.mp4)　·　720p / 24 fps / 约 60 MB / 无声

[![PARALLAX 四幕完整循环预览，点击打开高清 MP4](docs/demo.webp)](https://github.com/Gelassenheit-SEH/PARALLAX/raw/refs/heads/main/docs/Parallax.mp4)

录制演示了 **Powder 路线**及片尾对齐，用模拟输入完成选择与行走。下方有关键帧，想亲自选另一条路可以直接从 F4 开始。循环预览约 28 MB，暗场细节建议看高清版。

<details>
<summary>四幕关键帧与 Blender 多角度渲染（点击图片放大）</summary>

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

<p align="center">
  <a href="docs/gallery/frame-102.webp"><img src="docs/gallery/frame-102.webp" width="49%" alt="茶会中的两把椅子"></a>
  <a href="docs/gallery/frame-112.webp"><img src="docs/gallery/frame-112.webp" width="49%" alt="走近 Powder 椅子"></a>
</p>

<p align="center">
  <a href="docs/gallery/frame-125.webp"><img src="docs/gallery/frame-125.webp" width="49%" alt="Jinx 落座"></a>
  <a href="docs/gallery/frame-128.webp"><img src="docs/gallery/frame-128.webp" width="49%" alt="金属骨翼闭合"></a>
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

首次打开自动播放。固定时间轴约 134 秒，茶会选择和走近椅子的时间另计。

| 场景 | 可以试试 |
| --- | --- |
| F1 · Unheard | 开门后横拖，沿路线在两种文字投影之间移动。WASD 自由走动，离开路线后拖动可转头。播放中松键会平滑接回路线，暂停时按空格再接回。 |
| F2 · Help | 爆炸前停住，按 1、3 切到墙的两侧，看看同一秒发生了什么。 |
| F3 · The Promise | 绕过蔚的肩膀寻找 Cait。破裂后横拖调整碎片、回忆和宝石的视角。P 跳到信号棒前，C 跳到对峙前。 |
| F4 · The Choice | 拖动或按 1 / 3 对齐椅子，停留两秒。W / ↑ 靠近，S / ↓ 后退，抵达后自动落座。回拖到 103.94 秒按空格可重选。 |
| End · 片尾 | 慢慢横拖，让红蓝字片重新对齐。 |

- 前三幕拖动画面暂停观察，空格从当前视角续播。1 / 2 / 3 切换视角，0 恢复自动机位。第三幕平台可用滚轮缩放。
- 拖底部时间轴跨幕定位，左右键微调 0.1 秒。H 切换控制条，R 重播，Home / End 跳到首尾。
- 在虚拟环境中运行 `python main.py --preview --tea` 检查四幕、两条选择路线与时间回拖。输出位于 `output/18_choice`。`--movie` 与 `--passage` 需另装 OpenCV，和 `--preview` 一起使用。

## 项目结构

| 目录或文件 | 内容 |
| --- | --- |
| main.py | 窗口、四幕时间轴、交互与导出 |
| parallax/projection.py | 根据两张投影掩膜重建体素，上传实例数据 |
| parallax/unheard、rescue、promise | 三幕各自的场景、机位与 GLSL 着色器 |
| parallax/choice | 茶会、双椅视差、行走与落座、骨翼生长 |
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

第四幕从 `blender/Characters.blend` 中的站姿导出角色，使用 `tools/blender/17_tea/export.py` 生成 `actor.npz`。茶会道具与动作由程序生成。

生成的工程位于 tools/output，网格写到对应脚本旁。检查结果后再复制到 blender 和 assets/models，避免直接覆盖发布版。

## 素材说明

本项目为非官方学习创作。角色、剧情、台词及回忆片段中的原片截图来自《英雄联盟：双城之战》，相关权利归原权利人所有。Nanum Pen Script 和 Reenie Beanie 的 SIL Open Font License 随字体保存在 assets/fonts。
