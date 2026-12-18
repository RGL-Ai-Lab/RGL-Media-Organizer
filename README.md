![RGL Media Organizer](docs/banner.svg)

# RGL Media Organizer
**Organize a library without risking your originals.**

[Polski](README.pl.md) · [MIT](LICENSE) · [Validation](docs/VALIDATION.md)

A conservative Python utility based on the RGL media-library classification logic. It recognizes explicit movie years and single SxxExx episode numbers, pairs matching subtitles, and builds a conventional Movies/TV structure. It does not fetch metadata or guess unknown titles.

![Example library structure](docs/library.svg)

## Quick start

Python 3.9+; no third-party packages. Use files you have permission to access.

    git clone https://github.com/RGL-Ai-Lab/RGL-Media-Organizer.git
    cd RGL-Media-Organizer
    python3 media_organizer.py /path/to/source /path/to/new-library

The default is a JSON dry-run: no files are changed. Review the plan before copying.

    python3 media_organizer.py /path/to/source /path/to/new-library --copy

The destination must be a new directory with an existing parent, outside the source tree. Copies are created exclusively, checked with SHA-256, and originals are never removed. Sufficient free space is required. Destination collisions block the plan. Unrecognized videos are reported; unrelated files and symlinks are left alone. An interrupted or failed copy retains an .RGL_INCOMPLETE marker; review the destination manually before reuse.

## Limits

Version 0.1.0 handles conservative filename patterns, not every release naming scheme or multi-episode file. It is not a metadata scraper, downloader, or deduplication/deletion tool. Use a stable, trusted local filesystem; do not modify the source during copying. No production library was used in testing.

    python3 -m unittest -v

[RGL Open Source](https://github.com/RGL-Ai-Lab) · [YouTube](https://www.youtube.com/channel/UCF1jxJh6JCfRQazdSQlh79g) · [Patronite](https://patronite.pl/retrogaminglab)
