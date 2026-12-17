import json
from pathlib import Path
import subprocess as sp
import uuid
import shutil
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from core.timeline import mapping, output_time, remap_interval
from tools import kit


class Checks(unittest.TestCase):
    def test_ranges(self):
        m = mapping(10, [(2,4),(6,7)])
        self.assertIsNone(output_time(m,2))
        self.assertEqual(output_time(m,4),2)
        self.assertEqual(output_time(m,9),6)
        self.assertEqual(list(remap_interval(m,1,5)),[(1,2),(2,3)])

    def test_reject_bad_cuts(self):
        for cuts in [[(0,10)],[(3,6),(4,7)],[(-1,2)],[(9,11)],[(3,3)]]:
            with self.assertRaises(ValueError):
                mapping(10,cuts)

    def test_temporary_project(self):
        d = kit.ROOT / "tests" / uuid.uuid4().hex
        d.mkdir()
        self.addCleanup(shutil.rmtree, d)
        with patch.object(kit,"PROJECTS",d):
            p = Path(d)/"demo"
            clip = Path(d)/"ten seconds.mp4"
            sp.run(["ffmpeg","-v","error","-f","lavfi","-i","testsrc2=size=180x320:rate=24",
                    "-f","lavfi","-i","sine=frequency=440","-t","10","-c:v","libx264",
                    "-c:a","aac",str(clip)],check=True)
            self.assertEqual(kit.probe(clip)["streams"][0]["nb_frames"],"240")
            args=SimpleNamespace(project="demo",style="editorial",fps=None,voice=str(clip))
            kit.create(args)
            with self.assertRaises(ValueError):
                kit.create(args)
            cfg=p/"04_Edit/v001/project.json"
            data=json.loads(cfg.read_text())
            self.assertEqual(data["fps"],24)
            with self.assertRaisesRegex(ValueError,"No delivery"):
                kit.validate(p,delivery=True)
            data["fps"]=30
            cfg.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError,"settings"):
                kit.validate(p)
            data["fps"]=24
            cfg.write_text(json.dumps(data))
            (p/data["voice"]).write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError,"checksum"):
                kit.validate(p)
            self.assertGreater(clip.stat().st_size,1000)


