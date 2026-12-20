"""Adapter contract tests: fake local CLIs and real encoded fixture media."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SKILL=Path(__file__).resolve().parents[1]/"skills"/"copy-skills"
sys.path.insert(0,str(SKILL/"scripts"))
from external_render import validate,command,inspect,render

def spec(engine="remotion"):
    result=dict(engine=engine,width=160,height=90,fps=10,frames=10,audio="absent")
    if engine=="remotion":
        result.update(entry="index.tsx",composition="Main")
    return result

def fixture(root,engine):
    p=root/"node_modules"/".bin"
    p.mkdir(parents=True)
    binary=p/engine
    binary.write_text("#!/bin/sh\nexit 1\n")
    binary.chmod(0o755)
    (root/"index.tsx").write_text("// fixture")
    (root/"index.html").write_text("<html></html>")

def video(path):
    subprocess.run(["ffmpeg","-nostdin","-v","error","-f","lavfi","-i",
                    "color=blue:s=160x90:r=10:d=1","-c:v","libx264",
                    "-pix_fmt","yuv420p",str(path)],check=True)

@unittest.skipUnless(os.name=="posix","POSIX adapter")
class ExternalTests(unittest.TestCase):
    def test_validate_rejects_unknown_or_unbounded(self):
        for overrides in ({"fps":True},{"width":161},{"frames":36001},{"engine":"shell"},
                          {"composition":"--evil"},{"args":["--cloud"]}):
            with self.subTest(overrides=overrides),self.assertRaises(ValueError):
                validate(dict(spec(),**overrides))

    def test_commands_are_local_and_fixed(self):
        with tempfile.TemporaryDirectory() as tmp:
            for engine in ("remotion","hyperframes"):
                p=Path(tmp)/engine
                fixture(p,engine)
                cmd=command(p,spec(engine),Path(tmp)/"out.mp4")
                self.assertEqual(cmd[1],"render")
                self.assertNotIn("npx",cmd)
                self.assertNotIn("cloud",cmd)
                self.assertTrue(Path(cmd[0]).is_relative_to(p/"node_modules"))
                self.assertIn("--concurrency=1" if engine=="remotion" else "--no-best-effort",cmd)

    def test_rejects_external_entry_and_binary(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"project"
            fixture(p,"remotion")
            outside=Path(tmp)/"outside.tsx"
            outside.write_text("// fixture")
            (p/"escape.tsx").symlink_to(outside)
            with self.assertRaises(ValueError):
                command(p,dict(spec(),entry="escape.tsx"),Path(tmp)/"out.mp4")
            binary=p/"node_modules"/".bin"/"remotion"
            binary.unlink()
            binary.symlink_to(outside)
            with self.assertRaises(ValueError):
                command(p,spec(),Path(tmp)/"out.mp4")

    def test_approval_and_existing_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"project"
            fixture(p,"remotion")
            out=Path(tmp)/"out.mp4"
            out.write_bytes(b"unchanged")
            with self.assertRaises(PermissionError):
                render(p,spec(),out)
            with self.assertRaises(FileExistsError):
                render(p,spec(),out,True)
            self.assertEqual(out.read_bytes(),b"unchanged")

    def test_real_frame_grid_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"video.mp4"
            video(p)
            self.assertTrue(inspect(p,spec())["verified_frame_grid"])
            with self.assertRaisesRegex(ValueError,"decoded frames"):
                inspect(p,dict(spec(),frames=9))
            with self.assertRaisesRegex(ValueError,"frame timing"):
                inspect(p,dict(spec(),fps=20))

    def test_failed_engine_never_publishes(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"project"
            fixture(p,"remotion")
            out=Path(tmp)/"out.mp4"
            with self.assertRaises(subprocess.CalledProcessError):
                render(p,spec(),out,True,10)
            self.assertFalse(out.exists())

    def test_staged_render_publish_and_reject(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"project"
            fixture(p,"remotion")
            out=Path(tmp)/"out.mp4"
            good=Path(tmp)/"fixture.mp4"
            video(good)
            original=good.read_bytes()
            import external_render
            real_run=external_render.run
            def mock_run(cmd,*args,**kwargs):
                if cmd[1]=="render":
                    Path(cmd[4]).write_bytes(original)
                else:
                    return real_run(cmd,*args,**kwargs)
            with patch("external_render.run",side_effect=mock_run):
                self.assertTrue(render(p,spec(),out,True)["verified_frame_grid"])
                self.assertEqual(out.read_bytes(),original)
                bad=Path(tmp)/"bad.mp4"
                with self.assertRaises(ValueError):
                    render(p,dict(spec(),frames=9),bad,True)
                self.assertFalse(bad.exists())

    def test_changed_stage_never_published(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)/"project"
            fixture(project, "remotion")
            out = Path(tmp)/"out.mp4"
            def generate(cmd, *args):
                Path(cmd[4]).write_bytes(b"original")
            def replace(stage, spec):
                stage.write_bytes(b"changed")
                return dict(status="technical_checks_passed")
            with patch("external_render.run", side_effect=generate), \
                 patch("external_render.inspect", side_effect=replace), \
                 self.assertRaisesRegex(ValueError, "changed"):
                render(project, spec(), out, True)
            self.assertFalse(out.exists())
