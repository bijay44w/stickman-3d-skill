"""dub.py: Add Kokoro-82M voiceover + Whisper word-synced animated captions (+ optional SFX/music) to ANY video.

Usage:
    PY kit/dub.py input.mp4 script.json [--out dubbed.mp4] [--voice am_liam+am_puck] [--speed 1.15]
    PY kit/dub.py input.mp4 "Your narration text here." --out dubbed.mp4 --voice bm_george

Supports both JSON scripts (with per-line voices/quotes) and plain text (with optional `[voice_name]` tags per line,
e.g. `[bm_george] Pull over right now!`)."""
import json, os, re, shutil, subprocess, sys, tempfile
import numpy as np
from PIL import Image

KIT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KIT)
ENV = json.load(open(os.path.join(KIT, "env.json"), encoding="utf-8"))
FF = ENV["ffmpeg"]


def parse_script_input(src, voice="am_liam+am_puck", speed=1.18):
    """Accept a .json file, a .txt file, or raw narration text and return a script.json dict."""
    if os.path.exists(src):
        raw = open(src, encoding="utf-8").read().strip()
        if src.lower().endswith(".json"):
            d = json.loads(raw)
            if voice:
                d.setdefault("voice", voice)
            return d
    else:
        raw = src.strip()
    lines = []
    for ln in raw.splitlines():
        ln = ln.strip()
        if not ln:
            continue
        m = re.match(r"^\[([a-z]{2}_[a-z]+(?:\+[a-z]{2}_[a-z]+)?)\]\s*(.+)$", ln)
        if m:
            lines.append({"text": m.group(2).strip(), "voice": m.group(1), "speed": min(1.2, speed)})
        else:
            lines.append({"text": ln})
    if not lines:
        raise ValueError("Script is empty")
    return {"title": "Dubbed Video", "voice": voice, "speed": float(speed), "pause": 0.08, "lines": lines}


def probe_video(path):
    """Return (width, height, fps, duration_s) via ffmpeg."""
    err = subprocess.run([FF, "-hide_banner", "-i", path], capture_output=True, text=True).stderr
    dm = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", err)
    dur = int(dm.group(1)) * 3600 + int(dm.group(2)) * 60 + float(dm.group(3)) if dm else 10.0
    vm = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", err)
    w, h = (int(vm.group(1)), int(vm.group(2))) if vm else (1080, 1920)
    fm = re.search(r"(\d+(?:\.\d+)?)\s*fps", err)
    fps = float(fm.group(1)) if fm else 30.0
    return w, h, fps, dur


def dub_video(video_path, script_src, out_path=None, voice="am_liam+am_puck", speed=1.18,
              no_captions=False, music_path=None, sfx_cues=None, cap_y=0.72, progress_cb=None):
    """Generate Kokoro VO + Whisper word timing + animated captions onto `video_path` -> `out_path`."""
    import voice as vmod
    import finish as fmod
    import sfx as sfx_mod

    w, h, fps, vdur = probe_video(video_path)
    spec = parse_script_input(script_src, voice=voice, speed=speed)
    work = tempfile.mkdtemp(prefix="stickman_dub_")
    try:
        vmod.story = work
        vmod.spec = spec
        vmod.VOICE = spec.get("voice", voice)
        vmod.SPEED = float(spec.get("speed", speed))
        vmod.PAUSE = float(spec.get("pause", 0.08))
        os.makedirs(os.path.join(work, "vo"), exist_ok=True)
        if sfx_cues:
            json.dump({"cues": sfx_cues}, open(os.path.join(work, "sfx.json"), "w", encoding="utf-8"))
        if music_path and os.path.exists(music_path):
            shutil.copy2(music_path, os.path.join(work, "music" + os.path.splitext(music_path)[1]))

        vmod.main()
        timing = json.load(open(os.path.join(work, "timing.json"), encoding="utf-8"))
        dur = max(vdur, float(timing["video_end"]))

        # Configure finish.py caption scale for any video aspect ratio
        fmod.W, fmod.H = w, h
        fmod.CAP_Y = float(cap_y)
        fmod.CAP_PX = max(36, int(min(w, h) * 0.078))
        fmod.STROKE = max(4, int(fmod.CAP_PX * 0.095))
        fmod._cache.clear()
        caps = [] if no_captions else fmod.chunks(fmod.caption_words(timing))

        if not out_path:
            base, _ = os.path.splitext(video_path)
            out_path = base + "_dubbed.mp4"

        sfx_wav = sfx_mod.build_sfx_track(work, dur) if sfx_cues else None
        extra_audio = []
        if music_path and os.path.exists(music_path):
            extra_audio.append(("music", music_path))
        if sfx_wav:
            extra_audio.append(("sfx", sfx_wav))

        voice_wav = os.path.join(work, "voice.wav")
        def chain(v, idx_start, tail):
            lim = f"apad=whole_dur={dur:.3f},alimiter=limit=0.3:attack=2:release=50:level=disabled"
            if not extra_audio:
                return f"[{v}:a]{lim},{tail}"
            parts, mix_ins = [], [f"[{v}:a]"]
            for k, (kind_a, _) in enumerate(extra_audio):
                ai = idx_start + k
                lbl = f"a{k}"
                if kind_a == "music":
                    parts.append(f"[{ai}:a]volume=-18dB,afade=t=out:st={max(0, dur - 1.5):.2f}:d=1.5,atrim=0:{dur:.3f}[{lbl}]")
                else:
                    parts.append(f"[{ai}:a]volume=-6dB,atrim=0:{dur:.3f}[{lbl}]")
                mix_ins.append(f"[{lbl}]")
            return ";".join(parts) + f";{''.join(mix_ins)}amix=inputs={len(mix_ins)}:duration=first:normalize=0,{lim},{tail}"

        ln = "loudnorm=I=-14:TP=-1.5:LRA=11"
        mcmd = [FF, "-hide_banner", "-nostats", "-i", voice_wav]
        for kind_a, pa in extra_audio:
            mcmd += (["-stream_loop", "-1", "-i", pa] if kind_a == "music" else ["-i", pa])
        mcmd += ["-filter_complex", chain(0, 1, ln + ":print_format=json"), "-t", f"{dur:.3f}", "-f", "null", "-"]
        err = subprocess.run(mcmd, capture_output=True, text=True).stderr
        try:
            js = json.loads(err[err.rindex("{"):err.rindex("}") + 1])
            ln += (f":measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
                   f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
        except Exception:
            pass

        # Decode input video frames cleanly & pipe captioned RGB24 frames to output encoder
        dec = subprocess.Popen(
            [FF, "-loglevel", "error", "-i", video_path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
            stdout=subprocess.PIPE
        )
        enc_cmd = [FF, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", f"{fps:.3f}", "-i", "-",
                   "-i", voice_wav]
        for kind_a, pa in extra_audio:
            enc_cmd += (["-stream_loop", "-1", "-i", pa] if kind_a == "music" else ["-i", pa])
        enc_cmd += ["-filter_complex", chain(1, 2, ln + ",aresample=48000[a]"),
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}", "-movflags", "+faststart", out_path]
        enc = subprocess.Popen(enc_cmd, stdin=subprocess.PIPE)

        frame_bytes = w * h * 3
        i, ci = 0, 0
        last_im = None
        total_est = max(1, int(dur * fps))
        while True:
            raw = dec.stdout.read(frame_bytes)
            if len(raw) < frame_bytes:
                if i * (1.0 / fps) >= dur or last_im is None:
                    break
                im = last_im.copy()
            else:
                im = Image.frombytes("RGB", (w, h), raw)
                last_im = im.copy()
            t = i / fps
            while ci < len(caps) and t >= caps[ci]["e"]:
                ci += 1
            if ci < len(caps) and caps[ci]["s"] <= t < caps[ci]["e"]:
                age = t - caps[ci]["s"]
                sc_ = 1.0 + 0.14 * max(0.0, 1.0 - age / 0.1)
                c = fmod.render_caption(caps[ci]["text"], sc_)
                im.paste(c, (int(w / 2 - c.width / 2), int(h * cap_y - c.height / 2)), c)
            try:
                enc.stdin.write(im.tobytes())
            except BrokenPipeError:
                break
            i += 1
            if progress_cb and i % 30 == 0:
                progress_cb(min(99, int(i / total_est * 100)))
        dec.stdout.close(); dec.wait()
        enc.stdin.close(); enc.wait()
        if enc.returncode != 0:
            raise RuntimeError("ffmpeg encode failed in dub.py")
        if progress_cb:
            progress_cb(100)
        print(f"DUB DONE: {out_path} ({dur:.2f} s, {len(caps)} caption chunks, engine {timing.get('engine')})")
        return out_path, timing, caps
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2 or a[0] in ("-h", "--help"):
        sys.exit(__doc__)
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    dub_video(
        a[0], a[1],
        out_path=opt("--out"),
        voice=opt("--voice", "am_liam+am_puck"),
        speed=float(opt("--speed", "1.18")),
        no_captions="--no-captions" in a,
        music_path=opt("--music"),
    )
