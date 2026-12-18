import unittest,tempfile
from pathlib import Path
from media_organizer import classify,plan,execute
class Tests(unittest.TestCase):
    def test_movie(self):self.assertEqual(classify(Path("Example.Movie.2020.1080p.mkv")),("movie","Example Movie",2020))
    def test_series(self):self.assertEqual(classify(Path("Example.Show.S01E02.mkv")),("series","Example Show",1,2))
    def test_no_year(self):self.assertIsNone(classify(Path("unknown.mp4")))
    def test_multi(self):self.assertIsNone(classify(Path("Show.S01E01E02.mkv")))
    def test_unsafe(self):self.assertIsNone(classify(Path("Unsafe:Name.2020.mkv")))
    def test_plan_and_copy(self):
        with tempfile.TemporaryDirectory() as t:
            base=Path(t).resolve();src=base/"input";src.mkdir();out=base/"output"
            v=src/"Example.Movie.2020.mkv";v.write_bytes(b"synthetic-video")
            sub=src/"Example.Movie.2020.en.srt";sub.write_text("synthetic subtitle")
            (src/"notes.txt").write_text("keep")
            (src/"unknown.mp4").write_bytes(b"keep")
            moves,skipped,collisions=plan(src)
            self.assertEqual(len(moves),2);self.assertEqual(len(skipped),1);self.assertFalse(collisions)
            self.assertFalse(out.exists());execute(src,out,moves,collisions)
            self.assertEqual((out/"Movies/Example Movie (2020)/Example Movie (2020).mkv").read_bytes(),v.read_bytes())
            self.assertTrue((out/"Movies/Example Movie (2020)/Example Movie (2020).en.srt").exists())
            self.assertTrue(v.exists() and sub.exists() and (src/"notes.txt").exists())
            self.assertFalse((out/".RGL_INCOMPLETE").exists())
            with self.assertRaises(ValueError):execute(src,out,moves,collisions)
    def test_collision(self):
        with tempfile.TemporaryDirectory() as t:
            src=Path(t).resolve();(src/"a").mkdir();(src/"b").mkdir()
            for d in ("a","b"):(src/d/"Movie.2020.mkv").write_bytes(b"x")
            m,s,c=plan(src);self.assertTrue(c)
            with self.assertRaises(ValueError):execute(src,src.parent/"unused-output",m,c)
    def test_symlink(self):
        with tempfile.TemporaryDirectory() as t:
            src=Path(t).resolve();(src/"data").write_bytes(b"x");(src/"Movie.2020.mp4").symlink_to(src/"data")
            self.assertFalse(plan(src)[0])
    def test_overlap(self):
        with tempfile.TemporaryDirectory() as t:
            src=Path(t).resolve()
            with self.assertRaises(ValueError):execute(src,src/"out",[],[])
if __name__=="__main__":unittest.main()
