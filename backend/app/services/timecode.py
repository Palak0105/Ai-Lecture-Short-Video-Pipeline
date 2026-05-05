from __future__ import annotations


def mmss_to_seconds(mmss: str) -> float:
    mmss = mmss.strip()
    if ":" not in mmss:
        raise ValueError("Expected mm:ss")
    mm, ss = mmss.split(":", 1)
    return int(mm) * 60 + float(ss)


def seconds_to_mmss(seconds: float) -> str:
    if seconds < 0:
        seconds = 0
    mm = int(seconds // 60)
    ss = int(seconds % 60)
    return f"{mm:02d}:{ss:02d}"

