"""Read a cut plan and print edited cue timing as JSON."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.timeline import mapping, output_time, remap_interval


def conform(plan):
    spans = mapping(plan["duration"], plan.get("cuts", []))
    result = {"sourceToOutput": spans}
    for track in ("captions", "overlays", "sounds"):
        cues = []
        for cue in plan.get(track, []):
            start = cue["start"]
            if "end" in cue:
                for a, b in remap_interval(spans, start, cue["end"]):
                    cues.append(dict(cue, start=a, end=b))
            else:
                position = output_time(spans, start)
                if position is not None:
                    cues.append(dict(cue, start=position))
        result[track] = sorted(cues, key=lambda cue: cue["start"])
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path, help="JSON with duration, cuts and optional cue tracks in seconds")
    args = parser.parse_args()
    try:
        print(json.dumps(conform(json.loads(args.plan.read_text(encoding="utf-8-sig"))), indent=2))
    except (ValueError, TypeError, KeyError, OSError) as exc:
        parser.exit(2, f"Invalid cut plan: {exc}\n")
