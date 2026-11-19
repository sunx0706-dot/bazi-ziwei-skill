#!/usr/bin/env python3
"""拆解一条参考视频：镜头切换、口播文字、截图拼图、节奏统计。

用法：python3 analyze.py <视频.mp4> [--out 输出目录] [--scene 0.3] [--model small]
输出：
  report.md        镜头表（每个镜头的起止时间、时长、这段时间说的话）+ 节奏统计
  transcript.txt   口播逐句（带时间）
  shots/*.jpg      每个镜头中间一帧
  sheet.jpg        所有镜头缩略图拼图
依赖：ffmpeg；pip install faster-whisper（首次运行会下载语音模型）
"""
import argparse, os, re, subprocess, sys, wave
import numpy as np


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--out"); ap.add_argument("--scene", type=float, default=0.3)
    ap.add_argument("--model", default="small")
    a = ap.parse_args()
    out = a.out or os.path.splitext(a.video)[0] + "_拆解"
    os.makedirs(os.path.join(out, "shots"), exist_ok=True)
    dur = float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.video]).stdout.strip())

    # 1. 镜头切换
    r = sh(["ffmpeg", "-i", a.video, "-vf", f"select='gt(scene,{a.scene})',showinfo", "-an", "-f", "null", "-"])
    cuts = [0.0] + [float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)] + [dur]
    cuts = sorted(set(round(c, 2) for c in cuts))
    shots = [(cuts[i], cuts[i + 1]) for i in range(len(cuts) - 1) if cuts[i + 1] - cuts[i] > 0.15]

    # 2. 截图
    for i, (s, e) in enumerate(shots):
        sh(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{(s + e) / 2:.2f}", "-i", a.video, "-frames:v", "1",
            "-vf", "scale=480:-1", os.path.join(out, "shots", f"{i + 1:03d}.jpg")])
    cols = 6
    sh(["ffmpeg", "-y", "-loglevel", "error", "-pattern_type", "glob", "-i", os.path.join(out, "shots", "*.jpg"),
        "-vf", f"tile={cols}x{(len(shots) + cols - 1) // cols}:padding=4", os.path.join(out, "sheet.jpg")])

    # 3. 口播转文字
    wav = os.path.join(out, "audio.wav")
    sh(["ffmpeg", "-y", "-loglevel", "error", "-i", a.video, "-vn", "-ac", "1", "-ar", "16000", wav])
    segs = []
    try:
        from faster_whisper import WhisperModel
        w = wave.open(wav); audio = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        m = WhisperModel(a.model, device="cpu", compute_type="int8")
        for s in m.transcribe(audio, language="zh", initial_prompt="以下是普通话的句子。")[0]:
            segs.append((s.start, s.end, s.text.strip()))
    except Exception as ex:
        print("语音转文字失败：", ex)
    with open(os.path.join(out, "transcript.txt"), "w", encoding="utf-8") as f:
        for s, e, t in segs:
            f.write(f"[{s:6.1f}–{e:6.1f}] {t}\n")

    # 4. 报告
    lens = [e - s for s, e in shots]
    chars = sum(len(re.findall(r"[一-鿿]", t)) for _, _, t in segs)
    talk = sum(e - s for s, e, _ in segs) or 1
    lines = [f"# 视频拆解：{os.path.basename(a.video)}", "",
             f"- 时长：{dur:.1f} 秒",
             f"- 镜头数：{len(shots)}，平均每个镜头 {np.mean(lens):.2f} 秒（最短 {min(lens):.2f}，最长 {max(lens):.2f}）",
             f"- 口播：{len(segs)} 句，约 {chars} 字，语速约 {chars / talk * 60:.0f} 字/分钟",
             f"- 每句话平均对应 {len(shots) / max(1, len(segs)):.1f} 个镜头", "",
             "## 镜头表", "", "| # | 起 | 止 | 时长 | 这段时间的口播 |", "|---|---|---|---|---|"]
    for i, (s, e) in enumerate(shots):
        said = " / ".join(t for ss, ee, t in segs if ss < e and ee > s)
        lines.append(f"| {i + 1} | {s:.1f} | {e:.1f} | {e - s:.1f} | {said} |")
    open(os.path.join(out, "report.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    os.remove(wav)
    print("\n".join(lines[:7])); print("输出：", out)


if __name__ == "__main__":
    main()
