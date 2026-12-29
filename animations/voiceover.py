"""Narrates the finished videos with ElevenLabs and mixes the voice over the music.

  python voiceover.py --dry-run   count what would be generated (no API calls, no cost)
  python voiceover.py -e 1        one episode
  python voiceover.py             everything in narration.json
  python voiceover.py --clips     only generate the missing clips, no mixing

Needs ffmpeg and the environment variable ELEVENLABS_API_KEY. Clips are cached in out/vo,
so only changed lines (or a changed voice) are generated and paid for again.
Each video also gets an .srt subtitle file, timed to the voice."""
import argparse, hashlib, json, os, re, subprocess, sys, textwrap, time, urllib.error, urllib.request
from pathlib import Path

VOICE_ID = os.environ.get("ELEVENLABS_VOICE_ID", "qAZH0aMXY8tw1QufPN0D")  # Flint - Deep, Raspy, and Warm
MODEL = "eleven_v4"
HERE = Path(__file__).resolve().parent
VIDEOS = HERE.parent.parent / "sub videos" / "Isurus series - 8 episodes"
OUT = HERE.parent.parent / "sub videos" / "voiceover"
CACHE = HERE / "out" / "vo"
FMT = "aresample=48000,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo"


def cached(text):
    return CACHE / (hashlib.sha1(f"{VOICE_ID}|{MODEL}|{text}".encode()).hexdigest()[:16] + ".mp3")


def speak(text):
    path = cached(text)
    if path.exists():
        return path
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        sys.exit("Set ELEVENLABS_API_KEY first.")
    body = json.dumps({"model_id": MODEL, "inputs": [{"text": text, "voice_id": VOICE_ID}]}).encode()
    req = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-dialogue?output_format=mp3_44100_128",
                                 data=body, headers={"xi-api-key": key, "Content-Type": "application/json"})
    for wait in (5, 15, 30, 60, None):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                audio = r.read()
            break
        except urllib.error.HTTPError as e:
            sys.exit(f"ElevenLabs error {e.code}: {e.read().decode(errors='replace')[:500]}")
        except urllib.error.URLError as e:   # could not connect: nothing was generated, so trying again costs nothing
            if wait is None:
                sys.exit(f"Could not reach ElevenLabs ({e.reason}). Check the internet connection and run this again; finished lines are kept.")
            print(f"  no connection, trying again in {wait} s")
            time.sleep(wait)
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_bytes(audio)
    return path


def seconds(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(path)]))


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def subtitles(path, spoken):
    """One cue per sentence (long ones split at a word), sharing each clip's time by number of characters."""
    cues = []
    for at, length, text in spoken:
        parts = []
        for s in re.split(r"(?<=[^.!?]{7}[.!?])\s+", text):
            parts += textwrap.wrap(s, max(42, len(s) // -(-len(s) // 84) + 8)) if len(s) > 84 else [s]
        t, total = at, sum(map(len, parts))
        for p in parts:
            d = length * len(p) / total
            cues.append((t, t + d, "\n".join(textwrap.wrap(p, 46))))
            t += d
    path.write_text("\n".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{c}\n" for i, (a, b, c) in enumerate(cues, 1)), encoding="utf-8")


def mix(video, lines):
    total = seconds(video)
    cmd, parts, spoken, free = ["ffmpeg", "-v", "error", "-y", "-i", str(video)], [], [], 0.0
    for i, (start, text) in enumerate(lines):
        clip = speak(text)
        length = seconds(clip)
        at = max(start, free)
        if at - start > 0.5:
            print(f"  WARNING line {i + 1} starts {at - start:.1f} s late: shorten the line before it")
        if at + length > total:
            print(f"  WARNING line {i + 1} runs past the end of the video: shorten it")
        free = at + length + 0.3
        spoken.append((at, length, text))
        cmd += ["-i", str(clip)]
        parts.append(f"[{i + 1}:a]{FMT},adelay={int(at * 1000)}:all=1[v{i}];")
    n = len(lines)
    graph = "".join(parts) + "".join(f"[v{i}]" for i in range(n))
    graph += (f"amix=inputs={n}:normalize=0,apad=whole_dur={total},loudnorm=I=-16:TP=-1.5,{FMT},asplit=2[vo][key];"
              f"[0:a]{FMT}[m];[m][key]sidechaincompress=threshold=0.02:ratio=8:attack=50:release=600[duck];"
              "[duck][vo]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]")
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / f"{video.stem} - voiceover.mp4"
    subprocess.run(cmd + ["-filter_complex", graph, "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                          "-c:a", "aac", "-b:a", "192k", "-t", str(total), str(target)], check=True)
    subtitles(target.with_suffix(".srt"), spoken)
    print(f"  -> {target}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-e", type=int, help="episode number")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--clips", action="store_true", help="only generate the missing clips")
    args = ap.parse_args()
    script = json.loads((HERE / "narration.json").read_text(encoding="utf-8"))
    new = 0
    for prefix, lines in script.items():
        if args.e and prefix.split()[1] != f"Ep{args.e}":
            continue
        found = sorted(VIDEOS.glob(prefix + "*.mp4"))
        if len(found) != 1:
            sys.exit(f"Expected one video starting with '{prefix}' in {VIDEOS}, found {len(found)}")
        chars = sum(len(t) for _, t in lines if not cached(t).exists())
        new += chars
        print(f"{found[0].name}: {len(lines)} lines, {chars} new characters")
        if args.clips:
            for _, t in lines:
                speak(t)
        elif not args.dry_run:
            mix(found[0], lines)
    print(f"Total new characters: {new}")


if __name__ == "__main__":
    main()
