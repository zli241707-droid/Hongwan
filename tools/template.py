"""Generate a new 1.20.1 flat adventure world. No existing player data is imported."""
import gzip
import struct
import io
import json
import zipfile

def pack(fmt,*items):
    return struct.pack('>'+fmt,*items)

def txt(s):
    b=s.encode('utf8')
    return pack('H',len(b))+b

def nbt(v):
    if isinstance(v,tuple):
        k,x=v
        return k,pack({1:'b',4:'q',5:'f',6:'d'}[k],x)
    if isinstance(v,str):
        return 8,txt(v)
    if isinstance(v,int):
        return 3,pack('i',v)
    if isinstance(v,list):
        items=[nbt(x) for x in v]
        k=items[0][0] if items else 0
        assert all(i==k for i,d in items)
        return 9,pack('bi',k,len(v))+b''.join(d for _,d in items)
    if isinstance(v,dict):
        return 10,b''.join(pack('b',k)+txt(key)+p for key,x in v.items() for k,p in [nbt(x)])+bytes(1)
    raise TypeError(str(v))

def level():
    zero,one=(1,0),(1,1)
    flat=dict(type='minecraft:flat',settings=dict(biome='minecraft:plains',features=zero,lakes=zero,
        layers=[dict(block='minecraft:bedrock',height=1),dict(block='minecraft:stone',height=140),
                dict(block='minecraft:dirt',height=2),dict(block='minecraft:grass_block',height=1)],
        structure_overrides=[]))
    def dim(key,gen):
        return dict(type='minecraft:'+key,generator=gen)
    def other(key):
        end=key=='the_end'
        src={'type':'minecraft:the_end'} if end else dict(type='minecraft:multi_noise',preset='minecraft:nether')
        return dim(key,dict(type='minecraft:noise',biome_source=src,settings='minecraft:'+('end' if end else 'nether')))
    worldgen=dict(seed=(4,307020217),bonus_chest=zero,generate_features=zero,
        dimensions={'minecraft:overworld':dim('overworld',flat),'minecraft:the_nether':other('the_nether'),
                    'minecraft:the_end':other('the_end')})
    data=dict(DataVersion=3465,version=19133,Version=dict(Name='1.20.1',Id=3465,Series='main',Snapshot=zero),
        LevelName='红丸往事  |  307 宿舍',LastPlayed=(4,1798675200000),Time=(4,18000),DayTime=(4,18000),
        GameType=2,Difficulty=zero,DifficultyLocked=zero,hardcore=zero,allowCommands=zero,initialized=one,
        DragonFight={},SpawnX=-20,SpawnY=80,SpawnZ=-28,SpawnAngle=(5,180),WorldGenSettings=worldgen,
        DataPacks=dict(Enabled=['vanilla'],Disabled=[]),enabled_features=['minecraft:vanilla'],
        GameRules=dict(doDaylightCycle='false',doMobSpawning='false',doWeatherCycle='false',keepInventory='true',
                       spawnRadius='0',doFireTick='false',sendCommandFeedback='false',doImmediateRespawn='true'))
    return gzip.compress(b'\x0a\x00\x00'+nbt({'Data':data})[1],mtime=0)

def js(obj):
    return (json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode('utf8')

def archive(items,stored=False):
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z:
        for name,content in sorted(items.items()):
            info=zipfile.ZipInfo(name,date_time=(2026,12,31,0,0,0))
            info.external_attr=0o100644<<16
            z.writestr(info,content,compress_type=zipfile.ZIP_STORED if stored else zipfile.ZIP_DEFLATED)
    return buf.getvalue()
