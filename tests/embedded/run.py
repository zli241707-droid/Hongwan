#!/usr/bin/env python3
"""Run the mod's single-player test against the local 1.20.1 GameTest server."""
from pathlib import Path
import os
import sys
import argparse
import shutil
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--classes', type=Path, default=root/'build/classes')
p.add_argument('--libraries', type=Path, default=os.environ.get('HW_MC_LIBRARIES'))
p.add_argument('--smoke', action='store_true', help='skip tests/Probe.java')
p.add_argument('--commands', type=Path, nargs='*', default=[], help='extra files to syntax-check, one command per line')
p.add_argument('--execute', type=Path, nargs='*', default=[], help='extra files to syntax-check and execute')
p.add_argument('--paths', type=Path, help='verify walking routes after executing the scene, using points.txt')
p.add_argument('--template', type=Path, help='load an isolated copy of a save with level.dat')
p.add_argument('--keep', action='store_true', help='keep generated test world')
a = p.parse_args()
if not a.libraries or not a.libraries.is_dir():
    p.error('Set HW_MC_LIBRARIES or pass --libraries pointing at the generated Forge libraries/ directory')
libs = a.libraries.resolve()
jars = list(libs.rglob('*.jar'))
# Always load the unpatched SRG client first. These are the vanilla classes with SRG names.
srg = [j for j in jars if j.name == 'client-1.20.1-20230612.114412-srg.jar']
extra = [j for j in jars if j.name == 'client-1.20.1-20230612.114412-extra.jar']
if not srg or not extra:
    p.error('Missing vanilla 1.20.1 SRG or extra jars')
deps = [j for j in jars if 'net/minecraft/client/' not in j.as_posix()
        and not (j.name.startswith('forge-') and j.name.endswith('-client.jar'))
        and not j.name.startswith(('guava-25.', 'commons-io-2.4.', 'jopt-simple-6.', 'gson-2.10.jar','mixin-','log4j-slf4j-impl-'))]
build = root / 'build/embedded'
out = build / ('smoke-classes' if a.smoke else 'classes')
out.mkdir(parents=True, exist_ok=True)
cp = os.pathsep.join(map(str, [out, a.classes.resolve()] + srg + extra + sorted(deps)))
bin = Path(os.environ['JAVA_HOME']) / 'bin' if 'JAVA_HOME' in os.environ else Path()
src = [root/'tests/embedded/Embedded.java']
if not a.smoke:
    src += [root/'tests'/n for n in ('Probe.java','UiInput.java','UiCheck.java')]
subprocess.run([bin/'javac', '-encoding', 'UTF-8', '--release', '17', '-proc:none',
                '-cp', cp, '-d', out, *src], check=True, cwd=build)
args = ['-ea', '-Djava.awt.headless=true', '-Dfile.encoding=UTF-8', '-Xmx2g',
        '-Dhw.root='+str(root), '-cp', cp, 'cn.hongwan.Embedded']
if not a.smoke:
    args.append('--probe')
args += ['check:'+str(f.resolve()) for f in a.commands]
args += ['exec:'+str(f.resolve()) for f in a.execute]
if a.paths:
    args.append('paths:'+str(a.paths.resolve()))
def run(where):
    print('Testing in', where, flush=True)
    properties = []
    if a.template:
        src = a.template.resolve()
        if not (src/'level.dat').is_file():
            p.error('Template is missing level.dat: ' + str(src))
        shutil.copytree(src, Path(where)/'saves/hw', ignore=shutil.ignore_patterns('session.lock'))
        properties.append('-Dhw.template=true')
    return subprocess.run([bin/'java', *properties, *args], cwd=where, timeout=420).returncode
if a.keep:
    sys.exit(run(tempfile.mkdtemp(dir=build, prefix='world-')))
with tempfile.TemporaryDirectory(dir=build, prefix='world-') as temp:
    sys.exit(run(temp))
