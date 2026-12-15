# 端到端最小示例：20 秒城市弧线宣传片

照这个例子走一遍，就知道每个目录放什么、每一步跑什么命令。示例是虚构城市「江城」，换成你的城市时只换分镜表和提示词里的地名物名，流程不变。

## 前置条件（先确认，再开工）

- **生图 + 图生视频账号**：本 Skill 不内置付费 API。常用路线是 Google Flow（Nano Banana 生图 + Veo 图生视频）：Flow 没有官方 API，要么在网页里逐张手动生成，要么用 gflow 一类驱动真实浏览器登录态的工具批量跑。量级参考：生图通常免费或便宜，图生视频约 10 点/镜（Veo Lite 档），28 镜全动态约 280 点；先算预算再开工，被风控拦截立即停手，不要硬刷账号。其他平台（Seedance、可灵等）同理：能垫参考图生图、能锁机位图生视频即可。
- **本地环境**：Python 3.9+、FFmpeg（在 PATH 里），然后 `pip install -r claude-promo/requirements.txt`，跑 `python3 claude-promo/scripts/check_env.py` 确认无 ✗。
- **字体**：下载 [Noto Serif SC](https://fonts.google.com/noto/specimen/Noto+Serif+SC)（OFL 免费商用）放项目 `fonts/`，压字脚本要用。
- **配乐**：最省事默认路线是 CC0 真乐器按谱编曲（`scripts/music_engine.py`）或 Suno 生成纯音乐后 `slice_drop_bgm.py` 一刀骤停。拆别人视频的 BGM 原样发布会被平台识别同款音频，只适合学习/自用。
- **适用范围**：16:9 横屏、15–25 秒、城市/品牌题材、几何匹配剪辑。不适合竖屏、长视频、真人出镜口播。

## 目录结构实物

```text
my-promo/
  assemble_arc.json     # 从 templates/assemble-arc.example.json 复制改
  texts.json            # 压字清单，见本目录 texts.example.json
  storyboard.md         # 分镜表，见本目录 storyboard.example.md
  bgm/bgm.wav           # 配乐
  fonts/                # NotoSerifSC-*.otf
  guides/               # 从 claude-promo/guides/ 拷贝弧线底图
  raw_images/           # 垫图生出的首帧：s01.png s02.png ...（id 与分镜一致）
  raw_videos/           # 图生视频原始片段：s01.mp4 s02.mp4 ...（每条 4-8s）
  text/                 # make_text_overlay.py 生成的压字 PNG：s01.png ... finale.png
  review/               # pool_apex.json、逐镜片段、成片与预览
```

命名铁律：分镜 id（`s01`、`s02`…）在分镜表、首帧、动态、压字、配置 `order` 里必须完全一致，脚本全靠 id 对文件。

## 五步命令序列

```bash
# 0. 环境检查（在仓库根目录）
pip install -r claude-promo/requirements.txt
python3 claude-promo/scripts/check_env.py

# 1. 定配乐 + 测鼓点：先有 bgm/bgm.wav，再量鼓峰定切点网格
python3 claude-promo/scripts/measure_arc.py --bgm bgm/bgm.wav --out review/beats.json
#    （只测鼓点时可不给 --video；切点写进 assemble_arc.json 的 cuts）

# 2. 垫 guides/ 底图生首帧 -> raw_images/sXX.png（提示词见 prompts.example.md）
#    生图后先量弧顶：偏离目标线太远（>150px@1080p）的直接重生，别指望后期救

# 3. 首帧图生视频（锁机位）-> raw_videos/sXX.mp4，然后量素材池弧顶与漂移
python3 claude-promo/scripts/measure_arc.py --pool-dir raw_videos/ --out review/pool_apex.json

# 4. 生成压字 + 组装
python3 claude-promo/scripts/make_text_overlay.py texts.json --out text/
python3 claude-promo/scripts/assemble_arc.py assemble_arc.json

# 5. 复测成片 -> 把逐镜弧顶偏差填回配置 corrections -> 回到第 4 步重组装
python3 claude-promo/scripts/measure_arc.py --video review/promo.mp4 --bgm bgm/bgm.wav \
  --cuts 1.367,2.433,2.967 --order s01,s02,s03,s01 --duration 20.1 --out review/measure.json
```

迭代口径：组装 → 测量 → corrections → 重组装，一般 1–2 轮。达标线和报错排查见 `../../references/06-onboarding-and-troubleshooting.md`。

## 两套组装路线怎么选

| | assemble_arc.py（推荐，城市宣传片） | assemble.py（旧路线） |
|---|---|---|
| 配置 | `assemble_arc.json`，示例 `templates/assemble-arc.example.json` | `project.json`，示例 `templates/project-arc.json` |
| 素材 | 直接吃 `raw_videos/` 原始动态，组装时逐镜挑时间戳+弧顶校准 | 先 `prep_clips.py` 把素材预处理成 `shots/` 标准片段 |
| 压字 | 预生成透明 PNG 叠加（`make_text_overlay.py`） | 脚本内按 project.json 字段渲染跳切字 |
| 适合 | 鼓点逐点快切、弧顶量化验收、调色、迭代修正 | 同心圆模式、Blender/Code 三路混排、阶梯跳大字、首尾循环 |
| 帧率 | 常用 30fps | 常用 60fps |

新做城市/品牌弧线片直接用 assemble_arc 路线；要做同心圆或三路混排再走 assemble.py。两套配置格式不互通，不要把字段混着抄。
