"""Shared portable output/font settings; the entrypoint injects private runtime PATH."""
from pathlib import Path
import argparse,os
ROOT=Path(__file__).resolve().parents[1]
FONT=ROOT/'public/fonts/NotoSansSC-Variable.ttf'
def output_dir():
    p=argparse.ArgumentParser(add_help=False);p.add_argument('--out',type=Path,default=ROOT/'out');args,_=p.parse_known_args()
    out=args.out.expanduser().resolve();out.mkdir(parents=True,exist_ok=True);return out
def ffmpeg_font():return str(FONT.resolve()).replace('\\','/').replace(':','\\:')
