#!/usr/bin/env python3
"""按"剪辑单"把图片和视频片段剪成成片：镜头运动、转场、字幕。

用法：python3 assemble.py <剪辑单.json> <输出.mp4>

剪辑单格式：
{
  "fps": 24, "size": [1920, 1080],
  "font": "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
  "segments": [
    {"clip": "a.mp4", "start": 0, "dur": 6.5, "stop_motion": 12, "audio": true},
    {"image": "s03.jpg", "dur": 2, "move": "push", "in": {"type": "fadewhite", "dur": 0.5}},
    ...
  ],
  "subs": [{"t": 0, "end": 2, "text": "丙火日主，看过来看过来！"}, ...]
}
move: push 推 / pull 拉 / pan_right / pan_left / tilt_down / tilt_up / static / shake
in: 进入这一段的转场，type 为 ffmpeg xfade 的转场名（fade、fadewhite、fadeblack……），没有就是硬切。
字幕时间以成片时间为准；有转场时，前一段会自动加长转场时长，保证后一段按时出现。
"""
import json, os, subprocess, sys, tempfile

MOVES = {
    "push": ("1+0.10*on/{N}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
    "pull": ("1.10-0.10*on/{N}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
    "pan_right": ("1.12", "(iw-iw/zoom)*on/{N}", "ih/2-(ih/zoom/2)"),
    "pan_left": ("1.12", "(iw-iw/zoom)*(1-on/{N})", "ih/2-(ih/zoom/2)"),
    "tilt_down": ("1.12", "iw/2-(iw/zoom/2)", "(ih-ih/zoom)*on/{N}"),
    "tilt_up": ("1.12", "iw/2-(iw/zoom/2)", "(ih-ih/zoom)*(1-on/{N})"),
    "static": ("1.03", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
    "shake": ("1.06", "iw/2-(iw/zoom/2)+if(lt(on,12),14*sin(on*2.7),0)", "ih/2-(ih/zoom/2)+if(lt(on,12),10*cos(on*3.1),0)"),
}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit("ffmpeg 失败：\n" + " ".join(cmd) + "\n" + r.stderr[-2000:])


def main():
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    out = sys.argv[2]
    base = os.path.dirname(os.path.abspath(sys.argv[1]))
    fps = spec.get("fps", 24)
    W, H = spec.get("size", [1920, 1080])
    segs = spec["segments"]
    tmp = tempfile.mkdtemp(prefix="assemble_")

    # 有转场时，前一段加长转场时长
    durs = [s["dur"] for s in segs]
    for i in range(1, len(segs)):
        if segs[i].get("in"):
            durs[i - 1] += segs[i]["in"]["dur"]

    parts = []
    for i, (s, d) in enumerate(zip(segs, durs)):
        p = os.path.join(tmp, f"{i:03d}.mp4")
        if "clip" in s:
            src = os.path.join(base, s["clip"])
            vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"
            if s.get("stop_motion"):
                vf += f",fps={s['stop_motion']}"
            vf += f",fps={fps},format=yuv420p"
            run(["ffmpeg", "-y", "-ss", str(s.get("start", 0)), "-t", f"{d:.3f}", "-i", src,
                 "-vf", vf, "-an", "-c:v", "libx264", "-crf", "17", "-preset", "medium", p])
        else:
            src = os.path.join(base, s["image"])
            n = max(2, round(d * fps))
            z, x, y = (e.format(N=n - 1) for e in MOVES[s.get("move", "static")])
            vf = (f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},setsar=1,"
                  f"zoompan=z='{z}':x='{x}':y='{y}':d={n}:s={W}x{H}:fps={fps},format=yuv420p")
            run(["ffmpeg", "-y", "-loop", "1", "-i", src, "-vf", vf, "-frames:v", str(n),
                 "-c:v", "libx264", "-crf", "17", "-preset", "medium", p])
        parts.append(p)

    # 串起来：硬切用 concat，转场用 xfade
    inputs, chain, cur, t_end = [], "", "[n0]", durs[0]
    for k, p in enumerate(parts):
        inputs += ["-i", p]
        chain += f"[{k}:v]fps={fps},settb=1/{fps},setpts=PTS-STARTPTS[n{k}];"
    for i in range(1, len(parts)):
        tr = segs[i].get("in")
        lab = f"[v{i}]"
        if tr:
            off = t_end - tr["dur"]
            chain += f"{cur}[n{i}]xfade=transition={tr['type']}:duration={tr['dur']}:offset={off:.3f},settb=1/{fps}{lab};"
            t_end = off + durs[i]
        else:
            chain += f"{cur}[n{i}]concat=n=2:v=1:a=0,settb=1/{fps}{lab};"
            t_end += durs[i]
        cur = lab
    total = t_end

    # 字幕
    font = spec.get("font", "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc")
    fs = spec.get("font_size", 54)
    for k, sub in enumerate(spec.get("subs", [])):
        tf = os.path.join(tmp, f"sub{k}.txt")
        open(tf, "w", encoding="utf-8").write(sub["text"])
        lab = f"[s{k}]"
        chain += (f"{cur}drawtext=fontfile='{font}':textfile='{tf}':fontsize={fs}:fontcolor=white:"
                  f"borderw=4:bordercolor=black@0.85:x=(w-text_w)/2:y=h-text_h-70:"
                  f"enable='between(t,{sub['t']},{sub['end']})'{lab};")
        cur = lab
    chain = chain.rstrip(";")

    # 声音：保留标了 audio 的片段原声，其余静音
    aud = os.path.join(tmp, "audio.wav")
    run(["ffmpeg", "-y", "-f", "lavfi", "-t", f"{total:.3f}", "-i", "anullsrc=r=48000:cl=stereo", aud])
    t = 0.0
    mix_in, mix_f = ["-i", aud], []
    for i, (s, d) in enumerate(zip(segs, durs)):
        if i and segs[i].get("in"):
            t -= segs[i]["in"]["dur"]
        if s.get("audio") and "clip" in s:
            idx = len(mix_in) // 2
            mix_in += ["-ss", str(s.get("start", 0)), "-t", f"{d:.3f}", "-i", os.path.join(base, s["clip"])]
            mix_f.append(f"[{idx}:a]adelay={int(t*1000)}|{int(t*1000)},apad[a{idx}]")
        t += d
    if mix_f:
        labs = "".join(f"[a{j}]" for j in range(1, len(mix_f) + 1))
        af = ";".join(mix_f) + f";[0:a]{labs}amix=inputs={len(mix_f)+1}:duration=first:normalize=0[aout]"
        run(["ffmpeg", "-y"] + mix_in + ["-filter_complex", af, "-map", "[aout]", "-t", f"{total:.3f}", aud + ".mix.wav"])
        aud = aud + ".mix.wav"

    run(["ffmpeg", "-y"] + inputs + ["-i", aud, "-filter_complex", chain, "-map", cur, "-map", f"{len(parts)}:a",
         "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out])
    print(f"完成：{out}（{total:.1f} 秒）")


if __name__ == "__main__":
    main()
