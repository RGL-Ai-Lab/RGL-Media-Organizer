#!/usr/bin/env python3
"""Build a conservative media-library plan; optionally copy to a new directory."""
import argparse, hashlib, json, os, re, shutil, stat
from pathlib import Path
VIDEO={".mkv",".mp4",".avi",".mov",".m4v",".wmv",".mpg",".mpeg",".ts",".m2ts",".webm"}
SUB={".srt",".ass",".ssa",".vtt",".sub",".idx",".sup"}
EP=re.compile(r"(?i)(?<![a-z0-9])S(\d{1,2})[ ._-]*E(\d{1,3})(?![\d]|[ ._-]*E\d|[ ._-]*-\d)")
YEAR=re.compile(r"(?<!\d)((?:19\d{2}|20[0-3]\d))(?!\d)")
TAG=re.compile(r"(?i)(?:^|[ ._-])(?:2160p|1080p|720p|480p|4k|web[ ._-]?dl|webrip|bluray|bdrip|hdtv|dvdrip|x26[45]|hevc|remux)(?:$|[ ._-])")
LANG=re.compile(r"^\.[a-zA-Z]{2,3}(?:[-_][a-zA-Z]{2,4})?(?:\.(?:forced|sdh))?$|^\.(?:forced|sdh)$")

def title(s):
    s=re.sub(r"\s+"," ",s.replace("."," ").replace("_"," ")).strip(" -_.()[]")
    return s if s and not re.search(r'[<>:"/\\|?*\x00-\x1f]',s) and len(s.encode())<180 else ""

def classify(p):
    stem=p.stem
    m=EP.search(stem)
    if m:
        name=title(stem[:m.start()])
        if not name or int(m[2])==0 or re.search(r"(?i)\b(?:season|episode)\b",name):return None
        if re.search(r"(?i)(?:[ ._-]+E\d|[ ._-]+-\d|[ ._-]+S\d+E\d)",stem[m.end():]):return None
        return ("series",name,int(m[1]),int(m[2]))
    if re.search(r"(?i)\b(?:S\d{1,2}|E\d{1,3}|\d{1,2}x\d{1,3}|season|episode)\b",stem.replace("_"," ")):return None
    t=TAG.search(stem)
    prefix=stem[:t.start()] if t else stem
    matches=list(YEAR.finditer(prefix))
    if not matches:return None
    y=matches[-1]
    name=title(prefix[:y.start()])
    if not name or title(prefix[y.end():]):return None
    return ("movie",name,int(y[1]))

def destination(p,c):
    if c[0]=="movie":
        label=f"{c[1]} ({c[2]})"
        return Path("Movies")/label/(label+p.suffix.lower())
    _,name,s,e=c
    return Path("TV")/name/f"Season {s:02d}"/f"{name} - S{s:02d}E{e:02d}{p.suffix.lower()}"

def inventory(root):
    for base,dirs,files in os.walk(root,followlinks=False):
        dirs[:]=sorted(d for d in dirs if not (Path(base)/d).is_symlink())
        for name in sorted(files):
            p=Path(base)/name
            if not p.is_symlink() and p.is_file():yield p

def plan(root):
    files=list(inventory(root))
    videos=[p for p in files if p.suffix.lower() in VIDEO]
    subtitles=[p for p in files if p.suffix.lower() in SUB]
    moves=[];skipped=[];claimed=set()
    by_parent={}
    for p in subtitles:by_parent.setdefault(p.parent,[]).append(p)
    for p in videos:
        c=classify(p)
        if c is None:skipped.append({"source":str(p.relative_to(root)),"reason":"ambiguous media filename"});continue
        dst=destination(p,c)
        moves.append((p,dst))
        for sub in by_parent.get(p.parent,[]):
            if not sub.stem.startswith(p.stem):continue
            tail=sub.stem[len(p.stem):]
            if tail and not LANG.fullmatch(tail):continue
            if sub in claimed:
                skipped.append({"source":str(sub.relative_to(root)),"reason":"ambiguous subtitle"})
                continue
            claimed.add(sub)
            moves.append((sub,dst.with_name(dst.stem+tail.lower()+sub.suffix.lower())))
    counts={}
    for _,dst in moves:counts[str(dst).casefold()]=counts.get(str(dst).casefold(),0)+1
    # Block the complete plan on any destination collision rather than splitting a media pair.
    collisions=sorted(k for k,v in counts.items() if v>1)
    return moves,skipped,collisions

def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()

def copy_one(src,dst):
    if src.is_symlink() or not src.is_file():raise ValueError("Source changed")
    before=src.stat()
    dst.parent.mkdir(parents=True,exist_ok=True)
    if dst.parent.resolve()!=dst.parent:raise ValueError("Unsafe destination")
    with src.open("rb") as f,dst.open("xb") as out:
        shutil.copyfileobj(f,out,1024*1024);out.flush();os.fsync(out.fileno())
    after=src.stat()
    if (before.st_ino,before.st_size,before.st_mtime_ns)!=(after.st_ino,after.st_size,after.st_mtime_ns) or digest(src)!=digest(dst):
        raise ValueError("Copy verification failed; original retained")

def execute(root,dest,moves,collisions):
    if collisions:raise ValueError("Destination collision: no copies written")
    if dest.exists() or dest.is_symlink():raise ValueError("Destination must not exist")
    if root==dest or root in dest.parents or dest in root.parents:raise ValueError("Source and destination must not overlap")
    if dest.parent.resolve()!=dest.parent or not dest.parent.is_dir():raise ValueError("Destination parent must exist without symlinks")
    dest.mkdir()
    marker=dest/".RGL_INCOMPLETE"
    marker.write_text("Copy in progress; inspect if interrupted. Originals retained.\n")
    for src,rel in moves:
        if src.resolve()!=src or root not in src.parents or rel.is_absolute() or ".." in rel.parts:raise ValueError("Unsafe path")
        copy_one(src,dest/rel)
    marker.unlink()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path);p.add_argument("destination",type=Path);p.add_argument("--copy",action="store_true",help="Copy and verify into a NEW destination; never remove originals")
    a=p.parse_args()
    root=a.source.absolute();dest=a.destination.absolute()
    if root.resolve()!=root or not root.is_dir():p.error("Source must be a real directory, not a symlink")
    if root==dest or root in dest.parents or dest in root.parents:p.error("Source and destination must not overlap")
    moves,skipped,collisions=plan(root)
    report={"mode":"copy" if a.copy else "dry-run","files":[{"source":str(src.relative_to(root)),"destination":str(rel)} for src,rel in moves],"skipped":skipped,"collisions":collisions,"originals_removed":False}
    print(json.dumps(report,indent=2,ensure_ascii=False),flush=True)
    if collisions:return 2
    if a.copy:
        try:execute(root,dest,moves,collisions)
        except (OSError,ValueError) as e:
            print("Copy stopped: "+str(e)+"; originals retained.");return 3
        print("Copy verified; originals retained.")
    return 0
if __name__=="__main__":raise SystemExit(main())
