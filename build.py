"""Build from source using already installed JDK 17 and production SRG libraries."""
from pathlib import Path
from tools.template import level,archive,js
from tools import scenes,models
from data import story
import os, sys, shutil, subprocess, argparse, hashlib, zipfile, json, re, io

root=Path(__file__).resolve().parent
os.chdir(root)
VERSION='0.1.0'
TITLE='Hongwan-'+VERSION
BUILD=root/'build'
OUT=root/'dist'
CLASSES=BUILD/'classes'
WORLD=BUILD/'template'
FORGE='47.4.29'
# The tracked source is the public, fictionalized edition. Local overrides never ship.
LOCAL_NAMES=root/'.local'/'names.json'
aliases={}

def local_names(path):
    names=json.loads(path.read_text(encoding='utf8'))
    if not isinstance(names,dict) or not names or any(
        not isinstance(value,str) or not value or re.search(r'[|"\\\r\n~]',value)
        for pair in names.items() for value in pair
    ):
        raise ValueError('Expected a JSON object mapping character names to single-line labels')
    return names

def edition_text(text):
    for key,replacement in aliases.items(): text=text.replace(key,replacement)
    return text


def files(base):
    return {p.relative_to(base).as_posix():p.read_bytes() for p in base.rglob('*') if p.is_file() and not p.name.startswith('.')}

def write(base,items):
    for name,buf in items.items():
        f=base/name
        f.parent.mkdir(parents=True,exist_ok=True)
        f.write_bytes(buf)

def game_world():
    content=models.generate()
    if args.photos:
        for key,f in zip(('dorm','dinner'),args.photos):
            jpeg=f.read_bytes()
            if not jpeg.startswith(b'\xff\xd8'): raise ValueError('Expected JPEG')
            content['assets/hongwan/photos/'+key+'.jpg']=jpeg
    elif args.photo_pack:
        with zipfile.ZipFile(args.photo_pack) as pack:
            for key in ('dorm','dinner'):
                name='assets/hongwan/photos/'+key+'.jpg'
                content[name]=pack.read(name)
    content['pack.mcmeta'] = js(dict(pack=dict(pack_format=15,description='红丸往事 · 307 宿舍｜人物与道具')))
    # An optional, separate resource pack supplies hongwan:ending. No audio in builds.
    return {'level.dat':level(),'hongwan.story':b'hongwan-307-v1\n','resources.zip':archive(content)}

def compile_mod(lib):
    jars=[f for f in lib.rglob('*.jar') if not f.name.endswith(('-sources.jar','-javadoc.jar'))]
    srgs=[f for f in jars if f.name=='client-1.20.1-20230612.114412-srg.jar']
    if not srgs or not any(p.name==f'forge-1.20.1-{FORGE}-universal.jar' for p in jars):
        sys.exit('需要 1.20.1 SRG 和 Forge '+FORGE+' 的 libraries，请查看 README.md')
    # Put vanilla SRG classes first: Forge patched classes share the same public method names.
    cp=os.pathsep.join(map(str,srgs+sorted(p for p in jars if p not in srgs and not p.name.startswith(('client-1.20.1','forge-1.20.1-47.4.29-client')))))
    if CLASSES.exists(): shutil.rmtree(CLASSES)
    CLASSES.mkdir(parents=True)
    java=Path(os.environ['JAVA_HOME'])/'bin' if 'JAVA_HOME' in os.environ else Path()
    def call(*args): subprocess.run(list(map(str,args)),check=True)
    argfile=BUILD/'classpath.txt'
    argfile.write_text('-classpath\n"'+cp.replace('\\','/')+'"\n',encoding='utf8')
    sources=Path('src')
    if aliases:
        sources=BUILD/'local-src'
        if sources.exists(): shutil.rmtree(sources)
        write(sources,{k:edition_text(v.decode()).encode() for k,v in files(root/'src').items() if k.endswith('.java')})
    call(java/'javac','--release','17','-encoding','UTF-8','-proc:none','-d',CLASSES,'@'+str(argfile),*sorted(sources.rglob('*.java')))
    write(CLASSES,files(root/'resources'))
    scene=scenes.commands()
    points=scenes.POINTS
    grid=scenes.walkable()
    for r in story.rows:
        assert r[5] in points or not r[5],r
        assert r[8] in points or r[8] in ('','self','under'),r
        assert r[7] in ('walk','act','say','phone','choice','mini','close','auto','credits','done'),r
    data=CLASSES/'hongwan'
    write(data,{'map.mcfunction':('\n'.join(scene)+'\n').encode(),
                'points.txt':''.join(f'{k}|{x}|{z}|{l}\n' for k,(x,z,l) in points.items()).encode(),
                'floor.txt':''.join(f'{x} {z}\n' for x,z in sorted(grid)).encode()})
    story.export(data/'story.txt')
    script=data/'story.txt'
    script.write_text(edition_text(script.read_text(encoding='utf-8')),encoding='utf-8')
    assert all(edition_text(n) in script.read_text(encoding='utf8') for n in ('文翰','方阳','子睿'))
    print(f'{len(scene)} commands, {len(grid)} floor tiles, {len(story.rows)} story nodes',flush=True)
    ui=BUILD/'layout'
    ui.mkdir(exist_ok=True)
    call(java/'javac','--release','17','-encoding','UTF-8','-cp',CLASSES,'-d',ui,'tests/UiCheck.java')
    call(java/'java','-ea','-cp',str(ui)+os.pathsep+str(CLASSES),'cn.hongwan.UiCheck',data/'story.txt')
    jar=files(CLASSES)
    jar['META-INF/MANIFEST.MF']=b'Manifest-Version: 1.0\r\nAutomatic-Module-Name: cn.hongwan.story\r\n\r\n'
    return archive(jar)

def verify(blob,manual):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        assert z.testzip() is None
        names=z.namelist()
        assert all(not i.startswith('/') and '..' not in Path(i).parts for i in names)
        if not manual:
            idx=json.loads(z.read('modrinth.index.json'))
            assert idx['dependencies']=={'minecraft':'1.20.1','forge':FORGE}
        prefix='' if manual else 'overrides/'
        for i in ['level.dat','hongwan.story','resources.zip']:
            assert z.read(prefix+'saves/Hongwan-307/'+i)==(WORLD/i).read_bytes()
        with zipfile.ZipFile(io.BytesIO(z.read(prefix+'mods/'+TITLE+'.jar'))) as mod:
            assert mod.testzip() is None
            for key in ['cn/hongwan/Client.class','cn/hongwan/Hongwan.class','hongwan/map.mcfunction','META-INF/mods.toml']:
                assert key in mod.namelist()
            for name in mod.namelist():
                if name.endswith('.class'): assert name.startswith('cn/hongwan/')
                assert not name.endswith(('.ogg','.mp3','.wav'))
                if name.endswith(('.txt','.mcfunction','.toml')):
                    assert '三千美元' not in mod.read(name).decode()
    print('PASS package CRC, template, declared dependencies, content scan',flush=True)

def bundle(lib,test):
    OUT.mkdir(exist_ok=True,parents=True)
    jar=compile_mod(lib)
    world=game_world()
    write(WORLD,world)
    (BUILD/(TITLE+'.jar')).write_bytes(jar)
    if test:
        subprocess.run([sys.executable,'tests/embedded/run.py','--libraries',str(lib),'--classes',str(BUILD/(TITLE+'.jar')),'--template',str(WORLD)],check=True)
        subprocess.run([sys.executable,'tests/embedded/events.py','--libraries',str(lib),'--jar',str(BUILD/(TITLE+'.jar')),'--template',str(WORLD)],check=True)
    payload={'saves/Hongwan-307/'+name:b for name,b in world.items()}
    payload['mods/'+TITLE+'.jar']=jar
    if Path('docs/游玩说明.md').is_file():
        payload['Hongwan-README.md']=edition_text(Path('docs/游玩说明.md').read_text(encoding='utf8')).encode()
    index=dict(formatVersion=1,game='minecraft',name='红丸往事 · 307 宿舍',versionId=VERSION,files=[],
               summary='五段感情史。一部单人校园荒诞喜剧。进入单人游戏，选择随包存档。',
               dependencies={'minecraft':'1.20.1','forge':FORGE})
    data={'overrides/'+p:b for p,b in payload.items()}
    data['modrinth.index.json']=js(index)
    mr=archive(data)
    manual=archive(payload)
    verify(mr,False)
    verify(manual,True)
    write(OUT,{TITLE+'.mrpack':mr,TITLE+'-manual.zip':manual})
    source={}
    for folder in ['data','src','resources','tools','tests','docs']:
        for key,body in files(root/folder).items():
            if '__pycache__' not in key and not key.endswith(('.pyc','.class','.jar','.ogg')): source[folder+'/'+key]=body
    for name in ('build.py','README.md'):
        if Path(name).is_file(): source[name]=Path(name).read_bytes()
    if not args.share: write(OUT,{TITLE+'-source.zip':archive(source)})
    sums=[]
    for file in sorted(OUT.glob(TITLE+'*')):
        if not file.is_file(): continue
        sums.append(hashlib.sha256(file.read_bytes()).hexdigest()+'  '+file.name)
    (OUT/'SHA256SUMS.txt').write_text('\n'.join(sums)+'\n')
    print('\n'.join(sums))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--libraries',type=Path,default=os.environ.get('HW_MC_LIBRARIES'))
    parser.add_argument('--test', action='store_true',help='test compiled jar and generated world with GameTestServer')
    images=parser.add_mutually_exclusive_group()
    images.add_argument('--photos',type=Path,nargs=2,metavar=('DORM_JPEG','DINNER_JPEG'))
    images.add_argument('--photo-pack',type=Path,help='Local copy of the authorized world resources.zip')
    parser.add_argument('--share',action='store_true',help='Always build the public edition and ignore local names')
    args=parser.parse_args()
    if not args.share and LOCAL_NAMES.is_file():
        aliases=local_names(LOCAL_NAMES)
        print('Local edition with local name overrides. Use --share for public distribution.')
    else:
        args.share=True
    if args.share:
        TITLE+='-share'
        BUILD=BUILD/'share'
        OUT=OUT/'share'
        CLASSES=BUILD/'classes'
        WORLD=BUILD/'template'
        BUILD.mkdir(parents=True,exist_ok=True)
    if not args.libraries: parser.error('Set HW_MC_LIBRARIES or use --libraries <path>')
    bundle(args.libraries.expanduser().resolve(),args.test)
