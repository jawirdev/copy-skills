"""Check actual encoded fixture frames for the expected moving red shape."""
import json
from pathlib import Path
import subprocess
import sys

def center(path,seconds):
    raw=subprocess.check_output(["ffmpeg","-nostdin","-v","error","-ss",str(seconds),
             "-i",str(path),"-frames:v","1","-f","rawvideo","-pix_fmt","rgb24","-"])
    if len(raw)!=160*90*3:
        raise ValueError("Unexpected frame size.")
    points=[]
    for i in range(160*90):
        r,g,b=raw[3*i:3*i+3]
        if r>180 and g<120 and b<100:
            points.append(i%160)
    if len(points)<300:
        raise ValueError("Missing expected red card.")
    return sum(points)/len(points)

if __name__=="__main__":
    path=Path(sys.argv[1])
    a,b=center(path,0),center(path,.75)
    if abs(a-27.5)>5 or b-a<55 or b-a>85:
        raise ValueError(f"Unexpected motion: {a:.1f} -> {b:.1f}")
    print(json.dumps({"initial_center_x":a,"later_center_x":b,"displacement_px":b-a,
                      "status":"synthetic_motion_verified"},indent=2))
