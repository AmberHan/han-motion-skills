# han-motion-skills

AI 动态影像 Skill 的 han 优化版合集：圆弧宣传片、代码生成 MV、真乐器编曲、抖音音频拆取。

| Skill | 做什么 | 入口 |
|---|---|---|
| [claude-promo](claude-promo/SKILL.md) | Claude 同款圆弧地平线 / 同心圆匹配剪辑宣传片：弧顶锚点、垫图生图、等比校准、锁机位动态、鼓点硬切、脚本化测量 QA（卡点偏差 / 逐镜弧顶 / 色彩） | [教程](claude-promo/教程.md) |
| [music-mv](music-mv/SKILL.md) | 代码逐帧渲染的歌词 MV：Canvas/p5 多画风、歌词卡点、帧渲染合成 | [教程](music-mv/教程.md) |
| [real-music](real-music/SKILL.md) | CC0 真乐器采样按谱编曲：乐谱脚本、采样拉取、混音与 QA | [教程](real-music/教程.md) |
| [douyin-audio-extract](douyin-audio-extract/SKILL.md) | 抖音分享链接下载视频、拆 BGM、谱通量鼓点分析 | — |

## 关注与更新

微信公众号「**每日AI补给站**」：AI 城市宣传片成片与制作拆解、Skill 更新说明，以及每日 AI 资讯、羊毛和面经。在微信里搜「每日AI补给站」即可关注；关注后私信「宣传片」，可获取本仓库地址与使用入口。

## han 优化说明（2026-12-15）

本合集基于上游 [wish-motion/skills](https://github.com/wish-motion/skills)（commit `cb36ccb`）优化维护，主要改动：

- 每个 Skill 末尾新增「失败处理与跨平台补强」：网络拉取失败降级、长耗时命令防超时、帧缓存清理、无头 Linux/WSL 兜底、Windows 路径与编码注意事项。
- 明确外部生图/生视频的交互边界：Skill 不内置付费 API 脚本，无工具时导出结构化提示词清单。
- 演示 GIF 不入仓（保持仓库轻量），README 图片链回上游仓库。
- 脚本做过安全审查：外连仅限公开 CDN 字体/库与 CC0 采样源（jsDelivr、VCSL/VSCO-2-CE、bigsoundbank），无密钥、无个人路径、无下载后直接执行未知代码。

## 来源与许可

上游项目 [wish-motion/skills](https://github.com/wish-motion/skills)，作者 Winhao 及贡献者，MIT 许可证。根目录 [LICENSE](LICENSE) 与各 Skill 内 LICENSE/NOTICE 原样保留。优化版由 han 维护，问题反馈请先对照上游版本区分是上游问题还是优化引入的问题。

## 使用

把任一 Skill 目录复制到你的 Agent 技能目录（如 `~/.claude/skills/`），或直接让 Agent 读取对应 `SKILL.md` 按步骤执行。每个 Skill 先跑各自的 `check_env` 环境检查再开工。

### 第一次用 claude-promo 做城市宣传片（第一步干什么）

```bash
git clone https://github.com/AmberHan/han-motion-skills.git
cd han-motion-skills
pip install -r claude-promo/requirements.txt   # Python 3.9+，另需 FFmpeg 在 PATH 里
python3 claude-promo/scripts/check_env.py       # 无 ✗ 再开工
```

然后照 [端到端最小示例](claude-promo/examples/minimal-city-promo/README.md) 走：示例分镜表、示例提示词、目录结构、五步命令都在里面。前置门槛（生图/生视频账号、点数预算、字体、配乐版权）、验收达标线和报错排查见 [上手与排查](claude-promo/references/06-onboarding-and-troubleshooting.md)。注意：本合集不内置付费生图/生视频 API，Flow 等平台没有官方 API，需自备账号手动生成或用驱动浏览器登录态的工具。
