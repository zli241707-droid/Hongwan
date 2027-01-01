"""Build a private ending resource pack only from a local authorized Ogg Vorbis."""
import argparse, json, zipfile
from pathlib import Path

def create(source,output):
    if not source.is_file() or source.suffix.lower() != '.ogg':
        raise ValueError('需要本地 .ogg 文件')
    with source.open('rb') as fh:
        header=fh.read(4096)
    if not header.startswith(b'OggS') or b'\x01vorbis' not in header:
        raise ValueError('音频格式应为 Ogg Vorbis')
    if output.suffix.lower() != '.zip':
        raise ValueError('输出文件应为 .zip')
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr('pack.mcmeta',json.dumps({'pack':{'pack_format':15,'description':'红丸往事 · 本地片尾音源'}},ensure_ascii=False))
        z.writestr('assets/hongwan/sounds.json',json.dumps({'ending':{'sounds':[{'name':'hongwan:ending','stream':True}]}}))
        z.write(source,'assets/hongwan/sounds/ending.ogg')
    print('仅供本地使用，勿随整合包分发。请在资源包菜单启用',output)

if __name__=='__main__':
    p=argparse.ArgumentParser(description='只处理本人有权在游戏中使用的本地 Ogg Vorbis 文件。')
    p.add_argument('source',type=Path)
    p.add_argument('--output',type=Path,default=Path('.local/Hongwan-Local-Theme.zip'))
    args=p.parse_args()
    create(args.source,args.output)
