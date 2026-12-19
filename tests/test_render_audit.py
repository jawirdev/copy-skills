"""Ground-truth tests for engine-independent export and part checks."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL=Path(__file__).resolve().parents[1]/"skills"/"copy-skills"
sys.path.insert(0,str(SKILL/"scripts"))
from render_audit import audit, parts, rate, plan

def spec(**overrides):
    return dict(dict(width=160,height=90,fps=10,frames=10,audio="absent"),**overrides)

def video(path,frames=10,fps="10",audio_seconds=None):
    cmd=["ffmpeg","-nostdin","-v","error","-f","lavfi","-i",
         f"color=blue:s=160x90:r={fps}:d=2"]
    if audio_seconds is not None:
        cmd+=["-f","lavfi","-i",f"sine=frequency=440:duration={audio_seconds}",
              "-map","0:v:0","-map","1:a:0","-c:a","aac"]
    cmd+=["-frames:v",str(frames),"-c:v","libx264","-pix_fmt","yuv420p",str(path)]
    subprocess.run(cmd,check=True)

class RenderAuditTests(unittest.TestCase):
    def test_fractional_fps(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"clip.mp4"
            video(p,frames=30,fps="30000/1001")
            result=audit(p,spec(fps="30000/1001",frames=30))
            self.assertEqual(result["status"],"technical_checks_passed")
            self.assertEqual(result["decoded_frames"],30)

    def test_partial_video_with_full_audio(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            short=d/"short.mp4"
            video(short,frames=8)
            p=d/"misleading.mp4"
            subprocess.run(["ffmpeg","-nostdin","-v","error","-i",str(short),
                            "-f","lavfi","-i","sine=frequency=440:duration=1",
                            "-map","0:v","-map","1:a","-c:v","copy","-c:a","aac",str(p)],check=True)
            result=audit(p,spec(audio="present"),peak=False)
            self.assertEqual(result["status"],"fail")
            self.assertIn("decoded_frame_count: expected 10, got 8",result["issues"])
            self.assertIn("video_stream_duration_mismatch",result["issues"])
            self.assertAlmostEqual(result["audio"]["duration_ms"],1000,delta=25)

    def test_wrong_grid_same_frame_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"clip.mp4"
            video(p,fps="20")
            result=audit(p,spec())
            self.assertIn("video_pts_off_grid",result["issues"])

    def test_audio_duration_and_peak(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            base=d/"base.mp4"
            video(base)
            p=d/"mixed.mp4"
            subprocess.run(["ffmpeg","-nostdin","-v","error","-i",str(base),
                            "-f","lavfi","-i","sine=frequency=440:duration=0.5",
                            "-map","0:v","-map","1:a","-c:v","copy","-c:a","aac",str(p)],check=True)
            r=audit(p,spec(audio="present"))
            self.assertIn("audio_stream_duration_mismatch",r["issues"])
            self.assertIsNotNone(r["audio"]["true_peak_dbfs"])
            self.assertEqual(audit(p,spec(audio="present",audio_duration_ms=500))["status"],
                             "technical_checks_passed")

    def test_part_retry_and_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            video(d/"one.mp4",frames=5)
            video(d/"two.mp4",frames=4)
            m={"plan":spec(),"revision":"r1","parts":[
                {"id":"one","path":"one.mp4","start":0,"end":5,"exit_code":0,"revision":"r1"},
                {"id":"two","path":"two.mp4","start":5,"end":10,"exit_code":0,"revision":"r1"}]}
            r=parts(m,d)
            self.assertEqual(r["retry_ranges"],[{"id":"two","start":5,"end":10}])
            self.assertEqual(r["parts"][0]["status"],"technical_checks_passed")
            video(d/"two-retry.mp4",frames=5)
            m["parts"][1]["path"]="two-retry.mp4"
            self.assertEqual(parts(m,d)["status"],"parts_technical_checks_passed")
            m["parts"][1]["exit_code"]=None
            self.assertEqual(parts(m,d)["status"],"fail")
            m["parts"][1]["exit_code"]=0
            m["parts"][1]["revision"]="r0"
            self.assertEqual(parts(m,d)["status"],"fail")
            m["parts"][1]["start"]=4
            with self.assertRaises(ValueError):
                parts(m,d)

    def test_invalid_plan(self):
        for v in (True,0,"0/1","30/0","abc",121):
            with self.assertRaises(ValueError):
                rate(v)
        with self.assertRaises(ValueError):
            plan(spec(audio_duration_ms=500))
