#!/usr/bin/env python3
"""Build the final stereo mix for a studio video.

voice (centre) + quiet room tone + sound signature after the voice,
then two-pass EBU R128 loudnorm to the platform target (-14 LUFS, TP <= -1.5 dBTP).

usage: build_mix.py --voice v.wav --signature S1.wav --sig-at 31.19 --dur 32.97 --out mix.wav
       [--lufs -14] [--tp -1.5] [--room-db -52]
"""
import argparse, json, subprocess, sys


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        sys.exit(p.stderr[-2000:])
    return p.stderr


def measure(path):
    err = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af",
               "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])
    return json.loads(err[err.rindex("{"):err.rindex("}") + 1])


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--voice", required=True)
    a.add_argument("--signature")
    a.add_argument("--sig-at", type=float, default=0.0)
    a.add_argument("--dur", type=float, required=True)
    a.add_argument("--out", required=True)
    a.add_argument("--lufs", type=float, default=-14.0)
    a.add_argument("--tp", type=float, default=-1.5)
    a.add_argument("--room-db", type=float, default=-52.0)
    a.add_argument("--voice-delay", type=float, default=0.0)
    a.add_argument("--sfx", help="full-length sfx bed (wav, starts at 0)")
    a.add_argument("--sfx-db", type=float, default=-12.0)
    o = a.parse_args()

    pre = o.out + ".pre.wav"
    inputs = ["-i", o.voice,
              "-f", "lavfi", "-i", f"anoisesrc=color=brown:amplitude=1:seed=7:duration={o.dur}:sample_rate=48000"]
    vd = int(o.voice_delay * 1000)
    fc = (f"[0:a]aresample=48000,aformat=channel_layouts=stereo,adelay={vd}|{vd},apad,atrim=0:{o.dur}[v];"
          f"[1:a]highpass=f=60,lowpass=f=900,volume={o.room_db}dB,aformat=channel_layouts=stereo,"
          f"afade=t=in:d=0.4,afade=t=out:st={o.dur - 0.6}:d=0.6[r];")
    mix = "[v][r]"
    n = 2
    if o.signature:
        inputs += ["-i", o.signature]
        ms = int(o.sig_at * 1000)
        fc += f"[2:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},apad,atrim=0:{o.dur}[s];"
        mix += "[s]"
        n = 3
    if o.sfx:
        inputs += ["-i", o.sfx]
        fc += f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={o.sfx_db}dB,apad,atrim=0:{o.dur}[x];"
        mix += "[x]"
        n += 1
    fc += f"{mix}amix=inputs={n}:normalize=0:duration=first,atrim=0:{o.dur}[m]"
    run(["ffmpeg", "-y", "-hide_banner", *inputs, "-filter_complex", fc, "-map", "[m]", "-c:a", "pcm_s24le", pre])

    m = measure(pre)
    ln = (f"loudnorm=I={o.lufs}:TP={o.tp}:LRA=11:linear=true:"
          f"measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']},aresample=48000")
    run(["ffmpeg", "-y", "-hide_banner", "-i", pre, "-af", ln, "-c:a", "pcm_s24le", o.out])
    f = measure(o.out)
    print(json.dumps({"out": o.out, "I": float(f["input_i"]), "TP": float(f["input_tp"]),
                      "LRA": float(f["input_lra"])}))


if __name__ == "__main__":
    main()
