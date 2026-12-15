---
name: douyin-audio-extract
description: Download a Douyin video from a share link and extract its audio/BGM, with beat analysis. 抖音分享链接下载视频、拆音频、拿背景音乐、分析鼓点节奏时使用。
---

# 抖音视频下载与音频拆取

用户给抖音分享链接、要求下载视频 / 拆音频 / 拿 BGM / 分析鼓点时用本技能。

## 下载路线

首选免登录的 App 客户端 Feed 接口路线：开源项目
[ga-ven/douyin-wx-video-download](https://github.com/ga-ven/douyin-wx-video-download)
（MIT，零依赖 Node）走这条路，免 cookie、免签名、无水印、多档位。
使用前先自行审查该项目代码再运行，不要盲目执行第三方脚本。

不要试的旧路：网页版接口需要签名参数、分享页已不带视频数据、
老 iteminfo 接口已下线。

备选顺序：

1. yt-dlp（抖音提取器常要求 fresh cookies，成功率低，只作备选）。
2. 浏览器打开分享页取 video 直链（慢，可能遇登录墙）。
3. 让用户直接发视频文件。

下载后记下标题、作者、时长，并把文件改成 ASCII 名再处理，
避免中文 / emoji 文件名在后续脚本里出问题。

可直接跑的命令序列（先审查第三方代码，再执行；链接换成你的分享链接）：

```bash
# 1. 拉取并审查下载工具（只看不跑，确认无可疑外连/执行逻辑后再用）
git clone https://github.com/ga-ven/douyin-wx-video-download.git
cd douyin-wx-video-download && ls && cat README.md
#    按该项目 README 的用法传入分享链接下载，得到视频文件后改 ASCII 名：
mv <下载到的视频文件> ../video.mp4 && cd ..

# 2. 备选路线（成功率低，只作备选）
yt-dlp "<抖音分享链接>" -o video.mp4

# 3. 核对文件信息
ffprobe -v error -show_entries format=duration -of csv=p=0 video.mp4
```

## 拆音频与鼓点

```bash
ffmpeg -y -i video.mp4 -vn -c:a libmp3lame -b:a 192k audio.mp3
ffmpeg -y -i video.mp4 -vn -c:a pcm_s16le audio.wav   # 分析用
ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,r_frame_rate \
  -show_entries format=duration -of default=noprint_wrappers=1 video.mp4
```

鼓点分析：谱通量峰值（STFT + 加权频带差分 + find_peaks）比能量包络
更接近人耳听到的鼓点；实现见 claude-promo 的 `scripts/measure_arc.py`
里 `beats()`。注意机械逐个弱鼓点切镜不等于卡点：先看参考片的切镜
规律（主拍切、后段加密、结尾持镜），再定切点网格。

## 边界

- 只下用户给的公开链接，不批量抓取、不绕登录与付费内容。
- 拆出的 BGM 原样公开发布可能被平台识别为同款音频，提醒换曲或
  生成同节奏替代；自用 / 学习不限。
- 不把下载的视频 / 音频提交进公开仓库。
