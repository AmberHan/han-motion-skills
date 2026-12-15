# 上手前置条件、验收达标线与报错排查

新用户先读这一页再开工。端到端最小示例见
`examples/minimal-city-promo/README.md`。

## 前置条件与门槛

### 生图 / 生视频通道（最容易卡住的一步）

本 Skill 不内置付费 API，生图和图生视频要你自己有账号通道：

- **Google Flow**（Nano Banana 生图 + Veo 图生视频）是城市宣传片实测路线。
  Flow 没有官方 API：要么在网页里逐张手动生成、下载、改名放进
  `raw_images/` / `raw_videos/`，要么用 gflow 一类驱动真实浏览器登录态的
  工具批量跑（工具自备，先审查再运行，账号风控自担）。
- **量级**：生图通常免费或便宜；图生视频约 10 点/镜（Veo Lite 档），
  28 镜全动态约 280 点，返工重生另算。开工前先算预算，生成失败重试设
  上限；被风控拦截（403、验证码、账号异常）立即停手，不要硬刷。
- 其他平台（Seedance、可灵、GPT Image 等）也可以，硬要求只有两条：
  能垫参考底图生图（锁弧顶），能锁机位图生视频（机位不动）。

### 本地环境

```bash
python3 --version            # 需 3.9+
ffmpeg -version              # 需在 PATH 里，Windows: winget install ffmpeg
pip install -r claude-promo/requirements.txt
python3 claude-promo/scripts/check_env.py   # 无 ✗ 再开工
```

依赖含 librosa、opencv 等较重的库，首次安装要几分钟；装不上先看
check_env 的提示逐项补，不要跳过。字体下载
[Noto Serif SC](https://fonts.google.com/noto/specimen/Noto+Serif+SC)
（OFL 免费商用）放项目 `fonts/`，压字脚本 `make_text_overlay.py` 用。

### 配乐与版权

最省事默认路线二选一：CC0 真乐器按谱编曲（`scripts/music_engine.py`，
可商用无署名）或 Suno 生成纯音乐 + `slice_drop_bgm.py` 一刀骤停。
拆别人视频的 BGM 原样发布会被平台识别同款音频，只适合学习/自用；
成片发布记得开平台「内容由 AI 生成」声明。

### 适用范围

适合：16:9 横屏、15–25 秒、城市/品牌题材、几何匹配剪辑。
不适合：竖屏、长视频、真人出镜口播、剧情叙事。

## 两套组装路线（别混）

- **assemble_arc.py（推荐）**：城市/品牌弧线片。配置
  `templates/assemble-arc.example.json`，直接吃 `raw_videos/`，
  逐镜挑时间戳 + 弧顶等比校准 + 调色 + 压字 PNG，配合
  `measure_arc.py` 量化迭代。
- **assemble.py（旧路线）**：同心圆模式、Blender/Code 三路混排、
  阶梯跳大字、首尾循环。配置 `templates/project-arc.json` /
  `project-circle.json`，素材先经 `prep_clips.py` 预处理到 `shots/`。

两套配置字段不互通。迭代流程（新路线）：
组装 → `measure_arc.py` 复测 → 逐镜偏差填 `corrections` → 重组装，
一般 1–2 轮收敛。

## 验收达标线（脚本测量，不靠目检）

用 `measure_arc.py` 同口径量参考片和成片，达标线参考城市宣传片实测：

| 指标 | 达标线 | 说明 |
|---|---|---|
| 切点-最近鼓峰平均绝对偏差 | ≤40ms | 实测成片 38ms、参考片 39ms 同量级 |
| 切点偏差均值 | -30~0ms | 切点略早于鼓峰观感最跟拍 |
| ±33ms（±1 帧@30fps）命中率 | ≥40% | 弱细分鼓点不必逐个命中，漏主拍才算错 |
| 弧顶 Y 中位 | 目标值 ±10px | 城市片目标约画高 37–38%（1080p 约 400–412px） |
| 弧顶 Y 标准差 | ≤18px，优秀 ≤10px | 实测成片 7px；单镜偏差 ≤±30px |
| 弧顶 X 偏差 | ≤±60px | 偏太多说明构图不对称，重生 |
| 饱和度均值 | 0.55–0.70 | 参考片约 0.61–0.65；<0.45 是灰亮塑料感 |
| 亮度均值 | 0.35–0.55 | 偏暗有电影感，>0.6 多半过曝灰白 |
| R/B 比 | 1.3–1.9 | 暖调；约 1.2 偏冷，>2 过暖 |

不合格处理：弧顶偏差 >150px 或校准后主体残缺 → 重生该镜；
色彩不达标 → 先量再调 `grade`，压暗提对比 + 阴影偏青/高光偏暖，
不要单拉 saturation；卡点不达标 → 回鼓点网格改 `cuts`，
禁止等距网格冒充卡点。

## 报错排查症状对照表

| 症状 | 先查什么 | 处理 |
|---|---|---|
| 生图/生视频 403、验证码、生成被拒 | 账号风控或登录态失效 | 立即停手不要硬刷；等衰减后降速重试，或改手动网页生成。先确认不是本地网络/代理出口问题再归因风控 |
| check_env 报缺 cv2/soundfile/librosa | 依赖没装全 | `pip install -r claude-promo/requirements.txt` 后重跑；Windows 注意 python3 与 py -3 是不是同一个环境 |
| measure_arc 弧顶测不出（apex 为空） | 上半背景不纯净、主体太小、弧顶太高/太低 | 看该镜首帧：背景要有单色纯净区，主体圆顶填满下半幅；构图不对就重生，不要调阈值硬凑 |
| 弧顶漂移大（y_drift >60px） | 图生视频机位在动 | 组装只取稳定段；漂移 >120px 直接重生，提示词写死锁机位 |
| 场景检测切点数少于构造切点 | 相邻镜色调太近，检测阈值没过 | 不一定是漏切：核对 assemble_meta.json 的 bounds 与 cuts 一致即可，检测数仅供参考 |
| 组装后弧顶整体偏高/偏低 | target_y 与素材实际弧顶差太多 | 先量 pool_apex 中位，再定 target_y；zoom 太小校准不动时适当加大（1.15–1.25） |
| 压字看不清 | 浅底白字、字太小 | make_text_overlay 默认带顶部渐变+阴影；仍不清就加深背景或换深色主体镜，字号别低于画高 4% |
| 成片边缘拉伸条纹 | 校准平移触顶硬补 | 该镜重生；校准只许等比缩放+平移，绝不拉伸补边 |
| BGM 被平台识别同款 | 用了拆来的原曲 | 换 CC0 编曲或 Suno 生成同节奏替代 |
