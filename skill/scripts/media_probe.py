from __future__ import annotations
import json, subprocess, sys
from pathlib import Path

def probe(path: Path) -> dict:
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=index,codec_type,codec_name,width,height,r_frame_rate,channels,sample_rate", "-of", "json", str(path)]
    try:
        return json.loads(subprocess.check_output(cmd, text=True))
    except FileNotFoundError:
        return {"error": "ffprobe is not installed or not on PATH"}
    except subprocess.CalledProcessError as e:
        return {"error": f"ffprobe failed with exit code {e.returncode}"}

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: media_probe.py <media-file>")
    p = Path(sys.argv[1])
    if not p.is_file():
        raise SystemExit(f"file not found: {p}")
    print(json.dumps({"path": str(p.resolve()), "probe": probe(p)}, ensure_ascii=False, indent=2))
