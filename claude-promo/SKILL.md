---
name: claude-promo
description: 制作 Claude 宣传片同款高节奏几何匹配剪辑短片，同时支持圆弧地平线（Horizon Arc，共水平顶切线吻切圆族）与同心圆（Concentric Circle，同圆心变直径）两种构图模式。按五步流水线执行：明确主题与模式 → 先定音乐骨架（零前奏三音动机、Dadd9 持续根音、单色加密暗推、高潮悬崖骤停留白、单音回归闭环；支持 CC0 真乐器按谱编排或 Suno 曲一刀骤停加工）→ 画面与分镜设计（三档几何底图垫图、外轮廓与大物体内部结构弧混排、跨媒介 25%、亮暗成组交替、等比例自动校准）→ 三路分工激活全动态（自然流体走 AI 锁机位视频、精密旋转器物走 Blender 3D 物理渲染、平面手稿波谱与跳格刻度走 Code-to-Video 代码直出）→ 60fps 单帧硬切踩点组装、阶梯跳大衬线字、视线接力、首尾无缝循环与自动化 QA 体检。当用户说「做一条 Claude 同款圆弧宣传片」「做个圆弧地平线短片」「做同心圆匹配剪辑」「做球类/自然界正圆卡点宣传片」「做一个 20 秒品牌发布风格短片」或 make a Claude-style horizon arc / concentric circle match-cut promo video 时使用。不用于：给一首歌做完整剧情动画 MV、口播长视频剪辑包装、普通图文幻灯片拼接。
---

# 制作 Claude 同款圆弧地平线 / 同心圆匹配剪辑宣传片（claude-promo）

**核心原理**：这类短片之所以「全是 1 帧硬切却丝滑得像一镜到底」，不靠花哨转场特效，也不靠拿单一视频模型硬抽全部画面，而是靠四根支柱协同：
1. **先音乐、后画面**：零前奏脉冲推进 + 单色克制暗推 + 片名帧悬崖骤停空气留白 + 单音温柔回归闭环；
2. **精确几何锚点**：圆弧模式锁死正中水平顶切线 `(x=50%, y=50%)`（允许不同半径呼吸变化）；同心圆模式锁死正中圆心 `(x=50%, y=50%)`（允许直径在 30%–100% 屏高间自然变化）；
3. **三路分工激活全动态**：自然流体/活物交由 AI 锁机位视频，精密立体器物交由 Blender 3D 物理渲染，平面手稿/蓝图/波谱/跳格刻度交由 Code-to-Video 代码直出；
4. **单帧硬切 + 动势接力 + 首尾闭环**：全片零叠化，靠视线左→右或统一顺时针旋向做惯性接力，阶梯跳大衬线字每刀增一档不缩回，最末帧平滑回接第 0 帧实现无缝循环。

下文 `<skill>` 指本文件所在目录（如不确定位置，可在 `~/.agents/skills/claude-promo`、`~/.claude/skills/claude-promo`、`.claude/skills/claude-promo` 或当前项目 skills 目录下查找）；Windows 上命令里的 `python3` 可按环境换为 `py -3`。

## 硬底线（不可突破）

1. **关键停点等用户点头**：① 主题一句话与落版字 + 配乐试听、② 分镜与三路分工表、③ AI 垫图校准核验接触表、④ 占位预览或首版成片。返工最贵的环节先确认再推进（用户提前说「全交给你定」时跳过等待，但仍在回复里说明选了什么、为什么）。
2. **先定一句话，最后一个画面回答它**：在写分镜前必须先敲定一条能读懂的主题短句（例如 `Always / more / to discover -> stay curious` 或 `Nature / always / circles -> endlessly`），不能只堆砌好看的画面导致观众看完不知所云。
3. **机位锁死（arc 模式）或只绕正中圆心推拉（circle 模式）**：圆弧模式摄影机绝对静止不晃不摇，只允许弧线上下的局部元素动；同心圆模式可在组装阶段以精确圆心 `(50%, 50%)` 为锚点施加中心推拉运镜制造紧迫感（圆心 0 像素漂移），AI 生成素材本身仍必须锁死固定机位。
4. **绝不纵向硬拉伸或硬统一全部直径**：圆弧校准只允许等比例微调与平移，保留平/中/陡三档弯度差，筛除正中切线倾角 > 3° 的废片；同心圆校准只把实际圆心移到 `(50%, 50%)`，不强行把小瞳孔和大花盘缩成同样大小。
5. **100% 单帧硬切 + 字幕不缩回不乱跳**：严禁镜头间加叠化、模糊或变形转场；中后段压字每切一刀同步跳大一档、换句时不缩回、绝不为了躲某个元素而单独把某一镜的字突然抬高。
6. **必须跑自动化客观 QA 才能交片**：Agent 无法肉眼看视频、听声音。每版成片交付前必须运行 `scripts/qa_check.py`，核对接触表、首尾循环 PSNR、音频骤停落差与响度，并在同心圆模式下检查旋转方向是否统一顺时针。

## 开始之前

1. 运行环境检查：`python3 <skill>/scripts/check_env.py`。有 `✗` 缺失项时把安装命令列给用户，**征得同意后再安装**。
2. 一轮向用户问清 5 件事（用户已说清的直接采纳，不重复问）：
   - **主题与核心一句文案**（3 拍递增短句 + 骤停片名 + 尾奏署名）；
   - **构图模式**：`arc`（圆弧地平线）还是 `circle`（同心圆）；
   - **时长与画幅**：默认 16:9 横屏（`1920×1080` · `60fps` · `20 秒` · `20–23 镜`）；
   - **配乐路线**：路线 A（内置 CC0 真乐器按谱编排，卡点最准，首次需拉取公开采样）、路线 B（用户提供 Suno/现成渐强纯音乐，用脚本一刀加工骤停与循环）、路线 C（零采样脉冲预演先跑通画面）；
   - **制作工具条件**：是否有可用的生图/图生视频工具（GPT Image、Seedance、Veo、可灵等），以及本机/远程是否有 Blender（无 Blender 时可将器物镜改为 AI 视频或 Code-to-Video）。
3. 初始化项目工作目录（在用户指定的新建文件夹中执行）：
   ```text
   <项目目录>/
     project.json        从 <skill>/templates/project-arc.json 或 project-circle.json 复制修改
     bgm/                配乐 wav / mp3 / meta.json 与点缀音效 sfx/
     guides/             从 <skill>/guides/ 拷贝的 6 张 2048x1152 几何参考底图
     raw_images/         AI 垫图生成的原始静态首帧（s01.png ...）
     aligned/            scripts/align_shots.py 对正后的 1920x1080 首帧与 align_report.json
     raw_videos/         外部视频模型生成的 4–5 秒原始片段（s01.mp4 ...）
     blender_scripts/    Blender 3D 建模渲染脚本
     code_scripts/       Code-to-Video 60fps 渲染脚本
     shots/              所有三路通道统一交付的 1920x1080 60fps bt709 片段（s01.mp4 ...）
     fonts/              可选开源商用衬线字体（推荐 Noto Serif SC + Cormorant Garamond Italic）
     review/             校准接触表、成片 QA 接触表、各版预览与成片
   ```

## 第 1 步　定主题与音乐骨架（先音乐，后画面）

详细声学原理、和声法则与避坑清单见 `references/02-music-design.md`。

1. 先把片子要说的一句话拆成 **5 拍**：3 拍中后段递进短句 + 骤停片名 + 尾奏署名，确认总时长（默认 20.0s）、速度（116–122 BPM）、骤停时刻 `t_drop`（约 15.5–15.75s）与尾奏回归时刻 `t_return`（约 17.5s）。
2. 按选定的配乐路线产出 `bgm/bgm.wav` 与 `bgm/bgm.meta.json`：
   - **路线 A（CC0 真乐器按谱编排，最可控）**：如尚未拉取采样，询问用户后运行 `python3 <skill>/scripts/music_engine.py --fetch`；复制 `<skill>/templates/score_template.py` 修改乐谱（记住铁律：**同一时刻只留一条在动的线**，核心三音动机从 1/2/3/5 级音取并在 4 拍内错位循环，底层单向推起 D1/D2 持续根音，不堆杂乱打击乐，避免小提琴跳弓在高音区过久刺耳），运行产出 `.wav` 与 `.meta.json`。
   - **路线 B（外部/Suno 曲一刀骤停，零门槛）**：用 `references/02-music-design.md` 的 Suno 提示词生成渐强纯音乐；若已有骤停，直接跑 `python3 <skill>/scripts/analyze_bgm.py bgm/raw.mp3 -o bgm/bgm.meta.json`；若高潮停不干净，跑：
     ```bash
     python3 <skill>/scripts/slice_drop_bgm.py bgm/raw.mp3 -o bgm/bgm --start 0 --drop 15.5 --return-time 17.5 --duration 20.0 --bpm 118
     ```
   - **路线 C（先听节奏骨架）**：运行 `python3 <skill>/scripts/music_engine.py --sketch-demo bgm/bgm --bpm 120 --drop 15.75 --return-time 17.50`。
3. 改曲子一律存新编号文件名，不覆盖用户已听过的版本。

**停点 1**：向用户汇报音乐时长、BPM、骤停落差（dB）与推荐切点，请用户试听确认主题文字与配乐后再编分镜。

## 第 2 步　分镜规划与三路通道分工

构图语法与选材铁律见 `references/01-design-grammar.md`；提示词模板见 `references/03-visual-and-prompts.md`。

1. 基于 `bgm.meta.json` 的节拍切点编写 `storyboard.md` 并同步生成 `project.json`：
   - **切速推进**：前段 1.0–2.0s 展示细节 → 中段 0.5–0.85s 随字提速 → 高潮骤停前连续 4–6 刀压至 `0.20–0.38s` → 骤停尾镜 `4.0–4.5s`（含 0.5s 回接 s01 首帧循环）。
   - **构图与画风混排**：
     - 混排「独立外轮廓（约 60–70% 弧 / 35% 圆）+ 满屏大物体的内部结构弧/内圆（约 30–45%，如虹膜瞳孔、窑拱、表盘内环、花蕊、树冠、漩涡）+ 连续平面图纸/波纹（约 15–20%，如羊皮纸手稿、蓝图、坐标波谱、星轨、蛛网）」。
     - 每隔 3–4 个写实镜头穿插 1 个手绘/蓝图/剪纸/版画等非摄影画风；背景按「2–3 亮底、2–3 暗底」成组交替，高潮前最后 2–3 镜压暗接入骤停尾镜。
     - 避免 0.25–0.5s 一闪而过时看不懂或观感不适的题材；动物眼睛保留半脸轮廓以便一眼识别；植物保留自然环境与茎干。
   - **动势与视线接力**：arc 模式按视觉重心从左→中→右排列，或保持统一顺时针旋转；circle 模式全部旋转镜头统一顺时针，并为每镜配置中心推拉 `cam_zoom`（前缓推 + 偶尔微拉呼吸 + 高潮加速猛推 + 骤停后退释放）。
   - **三路分工标注**：将每镜显式标为 `ai_video`（自然流体/火焰/云海/活物）、`blender_3d`（立体旋转器物/精密齿轮/陶瓷/玻璃/立体剪纸）或 `code_2d`（圆规手稿/工程蓝图/脉冲波谱/跳格刻度/星轨/日全食/大气闭环）。
2. 先用占位卡跑通一版完整节奏预览（零等待、零费用）：
   ```bash
   python3 <skill>/scripts/assemble.py project.json --out review/animatic_preview.mp4 --qa-sheet review/animatic_qa.jpg
   ```

**停点 2**：把分镜表、三路分工清单（附外部 AI 生图/生视频清单）与 `review/animatic_preview.mp4` 交用户确认。

## 第 3 步　垫图生图与自动几何校准（AI 通道）

详细生图与避坑提示词见 `references/03-visual-and-prompts.md`。

1. 拷贝 `<skill>/guides/` 中对应的标准灰白参考底图（或用 `python3 <skill>/scripts/make_guides.py --out guides/` 生成）：
   - `arc` 模式按景别选 `arc-flat-2048x1152.png`（远景）、`arc-mid-2048x1152.png`（中景）、`arc-steep-2048x1152.png`（微距）；
   - `circle` 模式按大小选 `circle-small-38pct.png`、`circle-mid-58pct.png`、`circle-full-ripples.png`。
2. 仅为 `ai_video`（以及 circle 模式中需对称微旋的快切静态图）生成原始静态首帧至 `raw_images/sXX.png`。如调用需付费的外部 API，必须先预估花费征得用户同意；也可导出中英文双语提示词清单由用户在外部生图平台生成后放回 `raw_images/`。
3. 运行自动等比校准脚本并生成核验接触表：
   ```bash
   python3 <skill>/scripts/align_shots.py raw_images/ --out aligned/ --mode <arc|circle> --sheet review/aligned_qa.jpg
   ```
   - 打开 `review/aligned_qa.jpg` 逐张目检：arc 模式检查弧顶是否贴齐青色水平切线、倾角是否 ≤ 3°、有没有把球体画成小完整球；circle 模式检查圆心是否落在十字准星、有没有拖出破坏轮廓的桌面黑影。
   - 若自动检测对某张复杂图有偏差，将人工量取的 `(x, y)` 写入 `centers.json` 并加 `--centers-json centers.json` 重跑；严重歪斜或构图不对的镜头单独重画。

**停点 3**：把 `review/aligned_qa.jpg` 发用户确认构图与选材，同时交付对正后的 `aligned/sXX.png` 与对应中英文锁机位图生视频提示词清单。

## 第 4 步　三路并行激活全动态画面

详细 3D 坐标与代码直出细则见 `references/04-blender-and-code.md`。所有三路通道的最终产出统一为 `1920×1080`、`60fps`、`H.264 yuv420p bt709`、无音轨、时长比正片槽位多留 `0.20s` 余量，放入 `shots/sXX.mp4`：

1. **AI 锁机位视频通道（`ai_video`）**：
   - 提示词开头强制写死 `Fixed static camera locked on tripod, zero zoom, zero pan, zero camera rotation.`；对本身带有真实旋臂的流体（台风、海面漩涡），先顺原图真实物理方向生成，若与全片顺时针方向相反，后期直接无损水平镜像翻转即可（圆心在画面中轴，翻转后零偏移且物理旋臂仍完全合理）。
   - 生成的 4–5 秒原始片段存入 `raw_videos/sXX.mp4` 后，抽帧确认最稳区间（避开尾焰窜入文字区或后半段乱冒光斑），在 `project.json` 的 `shots[*].prep` 填好 `start` 与 `window`，一键截段提速转 60fps：
     ```bash
     python3 <skill>/scripts/prep_clips.py --project project.json --src raw_videos/ --out shots/
     ```
2. **Blender 3D 物理渲染通道（`blender_3d`）**：
   - 导入 `<skill>/scripts/blender_common.py`，用正交相机锁死标准圆弧（`flat/mid/steep`）或正圆原点 `(0, 0, 0)`；
   - 第 0 帧必须已处于运动状态（切入即有动势，绝不静止起步）；中后段压字镜头的文字净空区严禁溢光穿帮；
   - 每个镜头先调用 `render_check_frame()` + `make_verify_overlay()` 核对零像素偏差后再渲染完整帧序列并封装为 `shots/sXX.mp4`。
3. **Code-to-Video 代码直出通道（`code_2d`）**：
   - 复制 `<skill>/templates/code_shot_arc_template.py` 或 `code_shot_circle_template.py` 编写程序化 60fps 渲染脚本（如羊皮纸圆规一笔画弧、普鲁士蓝星轨蓝图、坐标纸脉冲波谱、十六分音符跳格刻度盘、晨露蛛网、北极星轨、日全食日冕、地球大气晨昏线），每镜先 `--check-only` 核对几何叠加图再全帧渲染。
   - circle 模式中 `0.25–0.51s` 的纯对称高清图（橙子切面、莲蓬、满月等），可直接用 `scripts/align_shots.py --spin-out shots/` 生成 60fps 锁圆心微旋片段。

## 第 5 步　帧级踩点组装、客观 QA 与迭代交付

详细组装参数与验收线见 `references/05-assembly-and-qa.md`。

1. 随时可以组装预览或最终成片（未到位镜头自动显示占位卡或对正静图预览）：
   ```bash
   python3 <skill>/scripts/assemble.py project.json --out review/promo_r1.mp4 --qa-sheet review/promo_r1_qa.jpg
   ```
   - 若在骤停帧点缀清脆拟音（如水滴落水声、齿轮锁定声），在 `project.json` 的 `drop_sfx` 配置路径、精确秒数与音量；
   - 确保片尾 `loop_blend_start` 设在最后 `0.5s`（文字完全淡出后），平滑回接 `s01` 第 0 帧。
2. 必跑自动化 QA 体检：
   ```bash
   python3 <skill>/scripts/qa_check.py review/promo_r1.mp4 --project project.json --sheet review/qa_check_r1.jpg [--check-spin]
   ```
   - 必须逐项确认并向用户汇报：**① 首尾循环 PSNR ≥ 38 dB；② 高潮骤停响度落差 ≥ 15 dB 且整体约 -14 ± 2 LUFS；③ 0 个非预期静帧幻灯片镜头；④ 若开启 `--check-spin`，把报告出的逆时针镜头 ID 加入 `project.json` 的 `hflip_shots` 并重渲**；
   - 打开 `review/qa_check_r1.jpg` 目视检查每一段压字是否清晰可读、有无被高亮主体压住、弧顶基线是否稳固不跳。
3. 用户看片提出修改意见后，每次迭代输出新版本号（`promo_r2.mp4`…），只重渲改动的镜头并重跑 `assemble.py` 与 `qa_check.py`。

**停点 4**：交付成片路径、规格、QA 量化数据与接触表，提醒用户发布时勾选平台「内容由 AI 生成」声明并核实所用字体/素材授权。

## 文件与工具索引

| 路径 | 用途 |
| --- | --- |
| `guides/` | 6 张开箱即用的 `2048×1152` 几何底图（圆弧平/中/陡 3 张 + 同心圆小/中/涟漪 3 张） |
| `references/01-design-grammar.md` | 音画设计语法：共水平切线圆族、同心圆变直径、三类构图混排、明暗交替、视线接力、字幕铁律 |
| `references/02-music-design.md` | 音乐设计细则：F#→E→A 三音动机、Dadd9 持续根音、单色暗推、骤停空气留白与三条落地路线 |
| `references/03-visual-and-prompts.md` | 三路分工决策树、GPT Image 双模式垫图提示词、AI 锁机位双语提示词与翻车避坑清单 |
| `references/04-blender-and-code.md` | Blender 4.x/5.x 正交坐标公式与避坑清单、Code-to-Video 60fps 架构与迪士尼 12 原则 |
| `references/05-assembly-and-qa.md` | `project.json` 字段说明、AI 片段截段提速、逆时针水平镜像、中心推拉曲线与 QA 过线标准 |
| `scripts/check_env.py` | 跨平台环境检测（只查不装） |
| `scripts/make_guides.py` | 按需重建全部 6 张（或自定义分辨率）圆弧与同心圆参考底图 |
| `scripts/analyze_bgm.py` | 分析任意外部 BGM 的 BPM、拍点、骤停窗并输出推荐切点 JSON |
| `scripts/slice_drop_bgm.py` | 把 Suno / 现成渐强音乐一键加工出「高潮骤停 + 高通空气留白 + 尾奏闭环」 |
| `scripts/music_engine.py` | CC0 真乐器采样拉取（VCSL + VSCO-2-CE）、按谱回放与平衡骤停混音引擎（附零采样脉冲预演） |
| `scripts/align_shots.py` | 自动校准 AI 生图（`arc` 等比贴切线防拉伸 / `circle` 单次 Lanczos 锁圆心 + 可选对称微旋 MP4） |
| `scripts/prep_clips.py` | 批量截段、提速、可选水平镜像，把外部 AI 视频转为标准 `1920×1080 60fps bt709` |
| `scripts/blender_common.py` | 通用 Blender 4.x/5.x 辅助库（正交几何锁死、GPU 探测、5.3 避坑、校验叠图、封装） |
| `scripts/assemble.py` | 通用 `project.json` 驱动 60fps 帧级硬切、跳切字幕、中心推拉、拟音叠加与无缝循环组装器 |
| `scripts/qa_check.py` | 成片自动化客观验收：首尾循环 PSNR、骤停落差与 LUFS、静帧检测、光流旋向检测与接触表 |
| `scripts/measure_arc.py` | 脚本化确定性测量（不用目检）：谱通量鼓点、场景检测切点、逐镜弧顶坐标（背景色距边界+抛物线拟合）、逐镜色彩统计、素材池弧顶漂移；先出数据表再按数据调参 |
| `scripts/assemble_arc.py` | 配置驱动组装：鼓点网格硬切、逐镜弧顶等比缩放+平移校准（绝不拉伸）、调色、压字叠加、BGM 混音；配合 measure_arc.py 迭代修正 |
| `scripts/make_text_overlay.py` | 压字 PNG 生成：texts.json 清单 → 透明 1920x1080 顶部衬线压字（地名·物名+英文小字/落版大字），供 assemble_arc.py 的 text_dir |
| `scripts/check_text_pos.py` | 压字位置校验：逐张量文字包围盒，中/英文行顶偏差 ≤±3px、中心 x ≤±4px 才达标（不合格退出码 1）；组装前必跑，防单镜文字上下跳 |
| `templates/` | `project-arc.json`、`project-circle.json`、`assemble-arc.example.json`（字段注释齐全）、`score_template.py` 与圆弧/同心圆代码镜头模板 |
| `examples/minimal-city-promo/` | 端到端最小示例：示例分镜表、示例提示词、压字清单、目录结构与五步命令；新用户先照这个走 |
| `references/06-onboarding-and-troubleshooting.md` | 前置条件与门槛（账号通道/点数/环境/版权/适用范围）、两套组装路线选择、验收达标线、报错排查症状对照表 |

## 失败处理与跨平台补强（han 优化版新增）

- **采样拉取失败降级**：路线 A `music_engine.py --fetch` 依赖 git 稀疏拉取 VCSL/VSCO 采样，受限网络下可能超时卡死。拉取超过约 3 分钟无进展就中断，先切路线 C（零采样脉冲预演）跑通画面节奏，或路线 B（现成曲一刀骤停），不要在拉取上死等。
- **外部生图/生视频边界**：本 Skill 不内置付费 API 脚本。当前环境有生图/图生视频工具就直接调用；没有就导出结构化双语提示词清单（每镜：底图档位、提示词、输出文件名 `raw_images/sXX.png`），由用户在外部平台生成后放回目录再继续校准。
- **目检环节的执行口径**：Agent 支持多模态读图时自检接触表；不支持时输出核验图路径并列检查项（弧顶贴线、倾角 ≤3°、无小完整球、压字可读）请用户确认，不要跳过停点假装已验。
- **QA 不达标调参映射**：首尾 PSNR <38dB → 检查 `loop_blend_start` 是否落在文字淡出后、s01 首帧与尾镜是否同构图；骤停落差 <15dB → 回到配乐路线重做骤停加工（`slice_drop_bgm.py` 参数或换曲）；LUFS 偏离 -14±2 → 组装后整体增益归一，不要逐镜改音量。
- **Blender 跨平台**：无头渲染命令 `blender -b -P <script.py>`；可执行文件路径用环境变量 `BLENDER_BIN` 统一指定（macOS 在 `/Applications/Blender.app/Contents/MacOS/Blender`）。无 Blender 时把 `blender_3d` 镜在 project.json 里改标 `code_2d` 或 `ai_video` 并换对应模板，不要留空镜。
- **无头 Linux**：Blender Eevee/OpenGL 在无显示器环境可能因缺 EGL 崩溃，优先 Cycles CPU 或改走 code_2d；字体缺失时先装 Noto Serif CJK 再组装，避免压字基线漂移。
- **Windows**：目录创建与文件复制用 Python `pathlib`/`shutil` 或 PowerShell，不要在 PowerShell 里跑 `mkdir -p`/`cp`。

## 城市宣传片实战教训（han 优化版新增，2026-12-15 南通版返工）

- **选材先检索城市特色**：定分镜前先查该城市的地标、非遗、美食、特色产业、地理格局（官方文旅/地方志优先），每镜必须能指认「这是哪座城的什么」，并标注地名（如「狼山 · 支云塔」「如东 · 文蛤」）。通用海面、芦苇、荷叶露珠、货轮、风机特写等换个城市也成立的镜头一律不用或降为过渡——观众对「与这座城无关」的容忍度为零。
- **每镜都要有文字**：参考爆款的版式是每镜顶部居中压字「地名 · 物名」白色衬线（约画高 4.5%）+ 下方英文大写小字（约 1.8%、字距拉开），随镜头硬切整句出现；开场与落版用大字城市名（约画高 9%），结尾可先「这里是」再切城市名。只在后段压几个小字、或字小靠边，都会被判定为「少了文字、格式丑」。压字区必须是上半干净背景，浅底时加柔和阴影保证可读。
- **弧顶垫图是硬性要求**：生图必须垫弧线底图（i2i 参考图）锁弧顶在画面正中；无垫图的文生图弧顶先天不齐，后期平移校准只能补一部分，还会补出边缘拉伸条纹。校准平移量触顶（约 ±130px@1080p）或出现条纹的镜头直接重生，不要硬修。
- **主体填满下半幅**：爆款构图是主体圆顶贴满下半幅左右边缘、上半纯净留白压字；主体太小、四周留白会显得空。提示词写明 subject fills entire lower half edge to edge。
- **动态补齐与点数预算**：静图快切只能算样片；定版尽量全动态（图生视频锁机位），先算点数预算（如 Veo Lite 10 点/条 × 镜数）再开工，生成失败重试要设上限、被风控拦截立即停手不要硬刷账号。
- **对照原片 QA**：交付前抽帧与参考原片并排比对文字版式、选材指认度、弧顶对齐、色彩饱和度，不只看技术指标。
- **卡点粒度：主拍逐点切，但不要为补弱鼓点扩镜数**：切点必须来自真实 onset 检测（谱通量峰值），禁止等距网格冒充卡点（实测等距网格与真实鼓点平均偏差 107ms、最大 278ms）。但切点网格以参考片/定版实测网格为准（城市片同 BGM 实测 34 镜），不要把细分军鼓/踩镲的每个弱鼓点都补成切点扩到 39 镜：补切增加素材复用、个别切点落在鼓前，节奏反而碎、观感变差（看片实证，用户判定扩镜版不如定版）。弱细分鼓点不必逐个命中，漏主拍才算错；只有音乐真正骤停留白处才持镜。交付前场景检测成片切点与鼓点逐一对照并汇报数据。
- **切点时序：鼓声先出，画面立刻跟上（后移 1 帧）**：组装时视频轨整体后移 1 帧（+33ms@30fps，音频不动、落版文字切换同步后移、总时长不变）。不移显「画面在鼓点前」，后移 2 帧（+67ms）显画面跟鼓慢。参考量级：cut−鼓点 onset 中位参考片约 +132ms、定版 +165ms。注意区分 onset（瞬态上升沿）与鼓峰：切点略早于鼓峰不等于画面在鼓声前。
- **不要运动插帧转帧率**：24fps 图生视频素材转 30fps 用 `fps=30` 直转，不要 `minterpolate` 运动插帧。直转约 19.5% 近重复帧看似顿挫，但卡点硬切题材下插帧涂抹让切镜变软、显得不跟拍，看片判定直转版更好——这与「插帧更平滑」的一般直觉相反，是此题材的实证结论，不要凭直觉改回去。
- **压字位置必须脚本校验**：压字全组固定参数生成（如 1920×1080 时 y=118、中文 54px），禁止逐镜改 y/字号。组装前跑 `scripts/check_text_pos.py <text目录>` 逐张量文字包围盒：中/英文行顶偏差 ≤±3px、中心 x ≤±4px。实战曾有一镜生成参数不一致、文字高出其他镜 52px，目检没发现、看片才被指出；超限镜按固定参数重生后复测。
- **弧顶验收量化**：逐镜测量弧顶位置（中心带垂直梯度峰或人工量取），目标锁同一 Y（参考原片约画高 37%，或项目定版值），镜间偏差标准差 ≤18px@1080p、单镜偏差 ≤±30px、顶点 X 偏差 ≤±40px。不合格镜等比缩放+平移校准（放大裁切留平移余量，绝不拉伸、不补边缘条纹），校准后复测；偏差过大（>150px）或校准后主体残缺的镜头重生。只说「弧顶居中」不算验收，必须出逐镜偏差表。
- **色彩规范（防灰亮塑料）**：交付前量化对比参考片与成片的饱和度/亮度/R-B 比。爆款参考通常高饱和（均值约 0.65）、偏暗（亮度均值约 0.34）、暖调（R/B 约 1.6）、青橙分离；AI 直出常偏灰偏亮偏冷（饱和约 0.44、亮度约 0.44、R/B 约 1.2）。组装时统一调色：先压暗提对比（S 曲线），colorbalance 阴影偏青、高光/中间调偏红橙，最后温和补饱和，禁止单拉 saturation。生图提示词同步写死色彩：单色纯净背景（深青/浓橙/纯黑夜空）、dark moody exposure、teal and orange palette，并负向排除 overcast/white sky/grey/washed out。
- **意境：微距几何而非风光远景**：主体圆顶填满下半幅左右贴边、上半纯净单色负空间；远景小主体+灰白天空占大半是意境泄气的头号原因，优先长焦特写/微距质感，现有素材可 1.3–1.9x 裁切放大救构图。排序按光线时间轴+材质交替（晨光冷调→暖金→红橙日落→深青夜景），明暗成组不频闪；文案每镜「地名 · 物名」指认感优先于抒情空话。
