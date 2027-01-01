"""Original single-level block set for 红丸往事. Python 3.9+, MC Java 1.20.1.

All coordinates are absolute. POINTS stores integer floor tiles; add 0.5 only
to x/z when teleporting, or aiming an effect. Commands use ordinary vanilla
block states and can also be run as one 1.20.1 function.
"""
import json
from collections import deque

POINTS = {
    'dorm': (-20, -28, '交换生宿舍'),
    'desk': (-20, -32, '宿舍书桌'),
    'bed': (-25, -32, '红丸的床'),
    'window': (-15, -33, '北窗'),
    'hall': (-20, -21, '宿舍走廊'),
    'toilet': (-31, -21, '洗手间'),
    'table': (-20, -11, '酒桌'),
    'gate': (0, 47, '校门'),
    'room': (25, -27, '阶梯教室'),
    'office': (38, -16, '班务办公室'),
    'library': (-35, 20, '图书馆'),
    'canteen': (-35, -1, '食堂'),
    'court': (27, 20, '投球线'),
    'park': (0, 7, '樱花街'),
    'shop': (40, 40, '第五街商店'),
    'mentor': (12, 40, '项目办公室'),
}


class District:
    def __init__(self):
        self.cmd = []

    def put(self, x, y, z, block):
        self.cmd.append(f'setblock {x} {y} {z} {block}')

    def box(self, x1, y1, z1, x2, y2, z2, block):
        assert (abs(x2-x1)+1)*(abs(y2-y1)+1)*(abs(z2-z1)+1) <= 32768
        self.cmd.append(f'fill {x1} {y1} {z1} {x2} {y2} {z2} {block}')

    def floor(self, x1, z1, x2, z2, block):
        self.box(x1, 79, z1, x2, 79, z2, block)

    def label(self, x, y, z, message, colour='#fff1ca', reach=.24):
        text = json.dumps(dict(text=message, color=colour), ensure_ascii=False,
                          separators=(',', ':'))
        self.cmd.append(
            f'summon text_display {x+.5:g} {y:g} {z+.5:g} '
            '{Tags:["hw_scene"],billboard:"center",alignment:"center",shadow:1b,'
            f'view_range:{reach}f,line_width:220,background:0,'
            f'brightness:{{block:15,sky:15}},text:\'{text}\'}}'
        )

    def chair(self, x, z, facing='north', wood='spruce'):
        # The tall edge of stairs is the back of the chair.
        back = {'north':'south','south':'north','east':'west','west':'east'}[facing]
        self.put(x, 80, z, f'{wood}_stairs[facing={back}]')

    def shell(self, x, z, u, w, floor, trim, roof, upper=0):
        b, p = self.box, self.put
        self.floor(x, z, u, w, floor)
        for X in [x, u]:
            b(X,80,z,X,84,w,'white_terracotta')
            b(X,81,z+2,X,83,w-2,'light_blue_stained_glass')
            for Z in range(z+1,w,5):
                b(X,80,Z,X,84,Z,trim)
        for Z in [z, w]:
            b(x,80,Z,u,84,Z,'white_terracotta')
            b(x+2,81,Z,u-2,83,Z,'light_blue_stained_glass')
            for X in range(x+1,u,5):
                b(X,80,Z,X,84,Z,trim)
        for X in [x, u]:
            for Z in [z,w]:
                b(X,80,Z,X,85,Z,trim)
        b(x,85,z,u,85,w,roof)
        b(x,84,z,u,84,z,trim)
        b(x,84,w,u,84,w,trim)
        for X in range(x+4,u-1,7):
            for Z in range(z+3,w-1,6):
                b(X,85,Z,X+1,85,Z,'ochre_froglight')
        if upper:
            # Non-enterable upper floors, lit from within.
            top = 85 + upper*5
            b(x+1,86,z+1,u-1,top-1,w-1,'gray_concrete')
            for y in range(86,top,5):
                for Z in [z,w]:
                    b(x,y,Z,u,y+3,Z,'bricks')
                    b(x+2,y+1,Z,u-2,y+2,Z,'cyan_stained_glass')
                    inside = Z+(1 if Z==z else -1)
                    b(x+2,y+2,inside,u-2,y+2,inside,'ochre_froglight')
                    for X in range(x+1,u,5):
                        b(X,y,Z,X,y+3,Z,trim)
                for X in [x,u]:
                    b(X,y,z,X,y+3,w,trim)
                    b(X,y+1,z+2,X,y+2,w-2,'light_blue_stained_glass')
                    inside = X+(1 if X==x else -1)
                    b(inside,y+2,z+2,inside,y+2,w-2,'ochre_froglight')
                    for Z in range(z+1,w,5):
                        b(X,y,Z,X,y+3,Z,'bricks')
                b(x,y+4,z,u,y+4,w,roof)
            # Rooftop service core and louvred vents.
            b(x+3,top+1,z+2,x+9,top+3,z+6,trim)
            for X in range(x+11,u-1,5):
                b(X,top+1,z+3,X+2,top+1,z+4,'iron_block')
                b(X,top+1,z+5,X+2,top+1,z+5,'polished_deepslate')

    def door(self, x, z, u, w, title=None):
        self.box(x,80,z,u,83,w,'air')
        self.box(x,84,z,u,84,w,'ochre_froglight')
        self.floor(x,z,u,w,'stripped_dark_oak_log[axis=x]')
        if title:
            self.label((x+u)/2,83.3,(z+w)/2,title,reach=.35)

    def groundwork(self):
        b, f = self.box, self.floor
        f(-60,-60,60,60,'grass_block')
        for side in (-60,60):
            b(side,80,-60,side,95,60,'barrier')
            b(-60,80,side,60,95,side,'barrier')
            b(side,80,-60,side,81,60,'stone_bricks')
            b(-60,80,side,60,81,side,'stone_bricks')
        # The boulevard sightline also points directly to the gate.
        for x,z,u,w in [
            (-6,-41,6,51),(-46,-22,51,-15),(-53,-5,54,6),
            (-51,17,49,23),(-49,29,52,34),(-43,-41,51,-36),
            (-23,-11,-14,15),(20,-14,29,10),(8,31,17,37),(35,31,45,37),
            (-4,51,4,59),
        ]:
            f(x,z,u,w,'stone_bricks')
            f(x+1,z+1,u-1,w-1,'polished_andesite')
        f(-3,-40,3,52,'smooth_stone')
        f(-27,-3,27,3,'smooth_stone')
        f(-12,-4,12,-4,'polished_deepslate')
        f(-12,-3,12,-3,'stone')
        b(-12,80,-3,12,80,-3,'rail[shape=east_west]')
        for z in range(-36,49,7):
            if -6 <= z <= 5:
                continue
            for x in (-4,4):
                self.put(x,79,z,'ochre_froglight')
        for x in range(-26,28,6):
            for z in (-2,2):
                self.put(x,79,z,'polished_diorite')

    def dorm(self):
        b, p, f = self.box, self.put, self.floor
        self.shell(-39,-36,-11,-7,'birch_planks','blue_terracotta','smooth_quartz',2)
        b(-28,80,-35,-28,84,-8,'calcite')
        b(-38,80,-25,-12,84,-25,'white_concrete')
        b(-38,80,-18,-12,84,-18,'white_concrete')
        b(-27,82,-18,-12,83,-18,'yellow_stained_glass')
        b(-38,81,-18,-29,82,-18,'light_gray_stained_glass')
        f(-27,-24,-11,-19,'polished_diorite')
        f(-38,-24,-29,-19,'light_gray_concrete')
        self.door(-11,-23,-11,-20,'榆园  ·  交换生宿舍')
        self.door(-22,-7,-18,-7,'公共休息室')
        self.door(-21,-25,-19,-25,'307')
        self.door(-22,-18,-18,-18)
        self.door(-28,-23,-28,-20,'洗手间')
        self.door(-28,-30,-28,-29,'洗衣房')
        self.door(-28,-13,-28,-11,'活动室')
        self.label(-19,82.45,-33.32,'毕业再说','#ffd383',.12)
        # A 1.5-block opening admits a crouched player. Keep the front row clear.
        b(-23,81,-35,-17,81,-34,'spruce_slab[type=top]')
        for x in (-23,-17):
            b(x,80,-35,x,80,-34,'stripped_spruce_log')
        b(-22,80,-34,-18,80,-34,'redstone_wire')
        p(-19,82,-34,'red_shulker_box[facing=up]')
        p(-22,82,-34,'lantern')
        b(-21,82,-35,-20,82,-35,'black_concrete')
        p(-17,82,-35,'potted_azalea_bush')
        p(-27,80,-33,'red_bed[facing=north,part=head]')
        p(-27,80,-32,'red_bed[facing=north,part=foot]')
        p(-27,80,-34,'barrel[facing=east]')
        p(-27,81,-34,'lantern')
        b(-27,80,-28,-27,82,-27,'bookshelf')
        b(-26,79,-30,-22,79,-28,'light_blue_wool')
        f(-25,-29,-23,-29,'blue_wool')
        b(-12,80,-35,-12,82,-32,'stripped_oak_log')
        b(-13,80,-34,-13,80,-33,'barrel[facing=west]')
        p(-13,81,-33,'potted_blue_orchid')
        p(-12,80,-28,'cyan_bed[facing=south,part=head]')
        p(-12,80,-29,'cyan_bed[facing=south,part=foot]')
        b(-17,80,-26,-14,81,-26,'bookshelf')
        self.label(-26.8,81.6,-32.5,'兽太  ·  上铺申请驳回','#fff1ca',.07)
        # Utility room, washbasins and toilet cubicles.
        for z in [-34,-32,-30,-28]:
            p(-37,80,z,'dispenser[facing=east]')
            p(-37,81,z,'iron_block')
            p(-36,81,z,'stone_button[face=wall,facing=east]')
        b(-32,80,-35,-30,81,-35,'barrel[facing=south]')
        b(-38,80,-24,-30,83,-24,'white_concrete')
        b(-38,81,-24,-35,82,-24,'cyan_stained_glass')
        for x in [-37,-35,-33]:
            p(x,80,-23,'water_cauldron[level=2]')
            p(x,81,-23,'tripwire_hook[facing=south]')
        for x in [-37,-34,-31]:
            p(x,80,-19,'quartz_stairs[facing=south]')
            b(x-1,80,-20,x-1,82,-19,'white_concrete')
        # Lounge, refrigerator and central table.
        f(-27,-17,-12,-8,'spruce_planks')
        f(-25,-17,-15,-10,'orange_terracotta')
        b(-23,81,-16,-17,81,-13,'stripped_dark_oak_log[axis=x]')
        for x in (-23,-17):
            for z in (-16,-13):
                p(x,80,z,'dark_oak_fence')
        b(-22,80,-13,-18,80,-13,'redstone_wire')
        for x in (-22,-20,-18):
            p(x,82,-16,'lever[face=floor,facing=south,powered=false]')
            p(x,82,-15,'flower_pot')
        p(-20,82,-13,'stone_button[face=floor,facing=south,powered=false]')
        for z in (-15,-13):
            self.chair(-24,z,'east')
            self.chair(-16,z,'west')
        for x in (-26,-25):
            b(x,80,-8,x,82,-8,'iron_block')
            p(x,81,-9,'stone_button[face=wall,facing=north]')
        b(-12,80,-15,-12,80,-9,'barrel[facing=west]')
        p(-12,81,-10,'cake')
        p(-12,81,-12,'brewing_stand')
        p(-12,81,-14,'lantern')
        for x in (-34,-32):
            self.chair(x,-10,'north','cherry')
            p(x,80,-12,'crafting_table')
        b(-35,81,-17,-31,83,-17,'black_concrete')
        self.label(-33,82,-16.3,'换台请先找遥控器','#ffe3a0',.11)
        for x in (-25,-15):
            p(x,80,-24,'barrel[facing=south]')
            p(x,81,-24,'potted_fern')
            b(x,85,-21,x+1,85,-21,'sea_lantern')

    def faculty(self):
        b,p,f = self.box,self.put,self.floor
        self.shell(11,-36,49,-10,'birch_planks','red_terracotta','smooth_quartz',2)
        b(32,80,-35,32,84,-11,'calcite')
        b(12,80,-21,48,84,-21,'white_terracotta')
        b(13,82,-21,30,83,-21,'glass')
        b(35,82,-21,45,83,-21,'light_blue_stained_glass')
        f(12,-20,31,-11,'polished_granite')
        f(19,-20,26,-11,'polished_diorite')
        self.door(11,-19,11,-15,'博学楼 · 西门')
        self.door(21,-10,25,-10,'博学楼')
        self.door(23,-21,26,-21,'中外班  ·  101')
        self.door(32,-18,32,-15,'班务办公室')
        self.door(32,-27,32,-25,'制图室')
        b(16,80,-35,29,84,-35,'stripped_spruce_log')
        b(17,81,-35,28,83,-35,'green_terracotta')
        self.label(23,82,-34.4,'第一节课   •   08:00   /   点名','#faffdc',.22)
        b(20,80,-33,25,80,-33,'spruce_planks')
        p(24,81,-33,'lectern[facing=north]')
        p(21,81,-33,'potted_cactus')
        for z in [-31,-28,-25]:
            for x in [14,19,27]:
                b(x,80,z,x+2,80,z,'oak_slab[type=top]')
                for col in [x,x+2]:
                    self.chair(col,z+1)
        b(14,80,-11,16,82,-11,'bookshelf')
        for x in [14,29]:
            p(x,80,-20,'chiseled_stone_bricks')
            p(x,81,-20,'potted_flowering_azalea_bush')
        b(26,81,-20,30,83,-20,'stripped_dark_oak_log')
        self.label(28,82,-19.4,'今日值日   /   班长','#ffeeab',.17)
        # An overworked copier, forms, and a second room across the aisle.
        for x in [34,44]:
            b(x,80,-19,x+2,80,-19,'dark_oak_planks')
            p(x+2,81,-19,'lantern')
            self.chair(x+1,-18)
        b(36,80,-12,43,80,-12,'barrel[facing=north]')
        b(38,81,-12,40,81,-12,'smooth_quartz_slab')
        b(47,80,-17,47,81,-14,'iron_block')
        p(46,81,-15,'stone_button[face=wall,facing=west]')
        self.label(46.5,82,-15,'缺纸  /  请手动进纸','#ffb2b2',.14)
        b(36,80,-31,44,80,-27,'cartography_table')
        b(33,80,-34,33,82,-29,'bookshelf')
        for x in [36,40,44]:
            self.chair(x,-26)
            self.chair(x,-32,'south')
        p(40,81,-29,'lantern')

    def library(self):
        b,p,f=self.box,self.put,self.floor
        self.shell(-50,11,-23,28,'spruce_planks','mud_bricks','sandstone',1)
        self.door(-23,18,-23,22,'图书馆')
        self.door(-37,28,-33,28,'图书馆  ·  南门')
        f(-49,19,-24,21,'red_terracotta')
        f(-36,12,-34,27,'red_terracotta')
        for z,w in [(13,17),(23,26)]:
            for x in [-48,-45,-42,-39,-31,-28]:
                b(x,80,z,x,82,w,'bookshelf')
                b(x,83,z,x,83,w,'dark_oak_slab')
                p(x,84,(z+w)//2,'lantern')
        b(-49,80,13,-49,83,26,'bookshelf')
        b(-37,80,13,-33,80,14,'stripped_dark_oak_log[axis=x]')
        p(-36,81,14,'lectern[facing=south]')
        p(-33,81,14,'lantern')
        self.label(-35,82.1,14,'借阅台   /   归还请走南门')
        for z in [15,25]:
            b(-26,80,z-1,-26,80,z+1,'oak_slab[type=top]')
            self.chair(-25,z,'west')
            p(-26,81,z,'lantern')
        self.label(-24,82,16.5,'闭馆 22:30','#eae0c9',.12)

    def canteen(self):
        b,p,f=self.box,self.put,self.floor
        self.shell(-51,-6,-29,6,'smooth_stone','yellow_terracotta','cut_sandstone')
        self.door(-29,-3,-29,1,'第二食堂')
        self.door(-37,6,-33,6,'第二食堂  ·  南门')
        f(-50,-2,-30,0,'yellow_terracotta')
        b(-49,80,-5,-49,80,5,'smoker[facing=east]')
        b(-47,80,-4,-47,80,4,'smooth_quartz')
        for z in [-3,0,3]:
            p(-47,81,z,'cake')
            self.label(-46.6,82,z,['加饭 0 元','今日例汤','糖醋里脊'][z//3+1])
        for x in [-43,-39,-33]:
            for z in [-4,3]:
                b(x-1,80,z,x+1,80,z,'smooth_quartz_slab[type=top]')
                for col in [x-1,x+1]:
                    self.chair(col,z+1,'north','acacia')
                    self.chair(col,z-1,'south','acacia')
        p(-30,80,5,'barrel[facing=west]')
        p(-30,81,5,'potted_azalea_bush')

    def court(self):
        b,p,f=self.box,self.put,self.floor
        f(13,8,41,29,'cyan_terracotta')
        f(15,9,39,28,'white_concrete')
        f(16,10,38,27,'stripped_acacia_log[axis=x]')
        f(22,10,32,17,'white_concrete')
        f(23,10,31,16,'warped_planks')
        for x in [21,33]:
            f(x,11,x,16,'stripped_spruce_log[axis=x]')
            f(x,13,x,13,'white_concrete')
        f(23,18,23,18,'white_concrete')
        f(31,18,31,18,'white_concrete')
        f(24,19,30,19,'white_concrete')
        f(26,20,28,20,'yellow_concrete')
        f(25,27,29,27,'white_concrete')
        for x in (24,30):
            p(x,79,26,'white_concrete')
        f(25,25,29,25,'white_concrete')
        b(27,80,9,27,85,9,'polished_blackstone_wall')
        b(27,84,9,27,84,11,'gray_concrete')
        b(25,83,11,29,85,11,'smooth_quartz')
        b(26,83,11,28,84,11,'red_concrete')
        p(27,84,11,'smooth_quartz')
        for x,z in [(26,12),(28,12),(27,13)]:
            p(x,83,z,'cut_red_sandstone_slab[type=top]')
            p(x,82,z,'iron_bars')
        self.label(27,85.2,11,'主场  00   ∶   00  客场','#ffed94',.26)
        for x in (14,40):
            for z in (9,28):
                b(x,80,z,x,86,z,'polished_blackstone_wall')
                b(x-1,87,z,x+1,87,z,'sea_lantern')
        for i in range(3):
            x = 43+i
            b(x,80,12,x,80+i,26,'smooth_quartz')
            b(x,80+i,12,x,80+i,26,'warped_stairs[facing=east]')
        self.label(15,81.1,23,'半场   03','#aafbeb',.2)

    def exchange(self):
        b,p,f=self.box,self.put,self.floor
        self.shell(7,35,22,48,'birch_planks','dark_prismarine','smooth_quartz',1)
        self.door(10,35,14,35,'远帆计划  ·  项目办公室')
        self.door(7,40,7,43,'远帆  /  接待')
        b(9,80,45,19,80,45,'dark_oak_planks')
        b(15,81,44,16,81,45,'smooth_quartz_slab')
        p(10,81,45,'potted_lily_of_the_valley')
        p(13,81,45,'lectern[facing=north]')
        p(18,81,45,'lantern')
        self.label(13,82.1,45,'PEER MENTOR   /   工时登记','#8ffff4',.2)
        for x in [11,14,17]:
            self.chair(x,46,'north','warped')
        b(21,80,37,21,82,45,'barrel[facing=west]')
        b(16,80,36,20,80,36,'warped_stairs[facing=north]')
        b(16,80,38,19,80,38,'warped_slab')
        self.shell(29,35,50,48,'smooth_quartz','polished_blackstone','black_concrete',2)
        self.door(38,35,42,35,'第五街   /   FIFTH AVE')
        self.door(29,40,29,43,'礼品柜台')
        b(29,84,34,50,84,34,'black_concrete')
        b(30,83,34,49,83,34,'yellow_terracotta')
        b(38,83,34,42,83,34,'air')
        for x in [32,35,44,47]:
            b(x-1,80,37,x+1,80,38,'polished_blackstone')
            b(x-1,81,37,x+1,81,37,'glass')
            p(x,81,38,'brewing_stand')
            p(x+1,81,38,'flower_pot')
            p(x-1,81,38,'potted_azure_bluet')
            b(x-1,82,37,x+1,82,37,'gold_block')
        f(38,36,42,47,'brown_terracotta')
        b(32,80,45,47,80,45,'polished_blackstone')
        b(32,81,45,47,81,45,'smooth_quartz_slab')
        b(38,81,45,41,81,45,'gold_block')
        for x,colour in [(32,'pink'),(36,'light_blue'),(43,'lime'),(47,'purple')]:
            p(x,81,45,colour+'_shulker_box')
            p(x,82,45,'end_rod')
        self.label(40,82.2,45,'赠礼包装  /  保留小票','#fff2b2')
        b(48,80,41,48,81,44,'gilded_blackstone')
        self.label(48,82,42,'香水专柜','#ffdfa0',.18)

    def gate(self):
        b,p,f=self.box,self.put,self.floor
        for x in [-9,7]:
            b(x,80,49,x+2,86,51,'bricks')
            b(x,81,49,x+2,84,49,'smooth_sandstone')
            b(x,80,49,x+2,80,51,'polished_deepslate')
            b(x,85,49,x+2,85,49,'ochre_froglight')
        b(-10,87,49,10,87,51,'dark_prismarine')
        b(-11,88,48,11,88,52,'dark_prismarine_slab')
        b(-6,85,50,6,86,50,'stripped_dark_oak_log[axis=x]')
        self.label(0,85.7,49.4,'榆  园  校  区      /      南  门','#ffde96',.46)
        for x in [-5,5]:
            p(x,84,50,'lantern[hanging=true]')
            b(x,80,51,x,81,51,'polished_andesite')
        for x in [-3,-1,1,3]:
            f(x,53,x,58,'white_concrete')
        self.label(0,81.8,51.4,'←   宿舍       教学楼   →','#fffcce',.20)

    def tree(self, x, z, variant=0):
        # Asymmetry, a branching trunk, and persistent leaf states. No growth
        # or random generation is needed to preserve the playback corridor.
        b, p = self.box,self.put
        wood, crown = [('cherry','cherry'),('oak','flowering_azalea'),
                       ('birch','birch'),('dark_oak','oak')][variant % 4]
        leaves = f'{crown}_leaves[persistent=true]'
        height = 84 + variant % 3
        sign = 1 if (x+z)%3 else -1
        b(x,80,z,x,height,z,wood+'_log')
        b(x+sign,height-1,z,x+2*sign,height-1,z,wood+'_log[axis=x]')
        p(x-sign,height,z,wood+'_log[axis=x]')
        b(x-2,height+1,z-2,x+2,height+2,z+2,leaves)
        b(x-1,height+1,z-3,x+1,height+1,z+3,leaves)
        b(x-3,height+1,z-1,x+3,height+1,z+1,leaves)
        b(x+sign,height,z-1,x+3*sign,height,z+1,leaves)
        b(x-sign,height,z-2,x-2*sign,height,z+1,leaves)
        b(x-1,height+3,z-1,x+1,height+3,z+1,leaves)
        p(x+2*sign,height-1,z-1,leaves)
        p(x-sign,height-1,z+1,leaves)

    def street(self):
        b,p,f = self.box,self.put,self.floor
        # A long line of pink crowns on either side of the tram rails.
        for z in [-8,9]:
            for x in [-8,8]:
                self.tree(x,z)
        for x,z,k in [(-8,-30,1), (8,-28,2), (-8,-14,2), (8,-14,1),
                      (-16,-2,0),(-24,5,0),(16,4,0),(25,5,0),(37,5,0),
                      (-18,11,2),(-18,26,1),(-9,26,1),(9,25,1),(9,15,2),
                      (25,38,2),(25,46,2),(-9,35,0),(-9,43,0),
                      (46,-3,1),(-46,9,1),(-31,-41,1),(8,-41,2),
                      (26,-41,2),(44,-41,1),(-47,-18,1),(-48,-30,2)]:
            self.tree(x,z,k)
        for z in [-41,-26,-11,14,29]:
            for x in [-6,6]:
                sign = -1 if x>0 else 1
                p(x,80,z,'polished_blackstone_bricks')
                b(x,81,z,x,84,z,'polished_blackstone_wall')
                b(x,85,z,x+sign,85,z,'polished_blackstone_slab')
                p(x+sign,84,z,'lantern[hanging=true]')
        for x,z in [(-24,-3),(-21,23),(43,5),(-45,31),(49,31),(-6,44),(5,44),(-42,-16),(52,-16)]:
            b(x,80,z,x,83,z,'dark_oak_fence')
            p(x,84,z,'ochre_froglight')
            p(x,85,z,'dark_oak_slab')
        # Flowers sit on moss beds. Restrict clusters to the outside
        # of the through paths so there is always a flat route to every goal.
        for x,z in [(-19,7),(-46,31),(-14,24),(8,-39),(15,-6),(34,-6),(35,7),(-48,-8),(-45,-40)]:
            f(x-2,z,x+2,z,'moss_block')
            for i,plant in enumerate(['blue_orchid','azure_bluet','allium','cornflower','lily_of_the_valley']):
                p(x+i-2,80,z,plant)
        for x,z in [(-15,16),(-12,28),(12,-7),(32,-7),(40,7)]:
            b(x-1,80,z,x+1,80,z,'spruce_stairs[facing=north]')
            for edge in [x-2,x+2]:
                p(edge,80,z,'spruce_slab[type=top]')
        # Travel cues, plus a printer at the end of the library's main axis.
        self.label(0,82.2,42,'宿舍 ↖     ↑ 樱花街     ↗ 东楼','#ffdb79',.22)
        self.label(-5,81.8,20,'← 图书馆','#ffe4af',.21)
        self.label(5,81.8,20,'球场 →','#a0fffa',.21)
        self.label(-6,82,1,'食堂 ↖','#fff3ac',.17)
        self.label(12,84.8,-9.25,'东楼  ·  101 教室','#fff0c0',.32)
        b(-37,80,17,-36,81,17,'smooth_quartz')
        b(-37,82,17,-36,82,17,'polished_blackstone_slab')
        p(-36,81,18,'stone_button[face=wall,facing=south]')
        self.label(-36.5,82.6,17,'复印  /  每页 0.1 元','#bfeff1',.12)
        # A four-lobed compass rose inlaid in the park.
        for dx,dz in [(1,0),(-1,0),(0,1),(0,-1)]:
            b(dx,79,7+dz,2*dx,79,7+2*dz,'cut_sandstone')
        p(0,79,7,'ochre_froglight')
        p(0,80,5,'chiseled_stone_bricks')
        p(0,81,5,'lever[face=floor,facing=south,powered=false]')
        # Gate pillars and lanterns extend west into the garden path.
        f(-26,37,-6,43,'polished_andesite')
        f(-25,38,-7,42,'stone_bricks')
        for z in [36,44]:
            b(-29,80,z,-13,80,z,'azalea_leaves[persistent=true]')
        # Tiered roofs and clock face on a closed west tower.
        b(-47,80,35,-30,89,48,'bricks')
        b(-48,90,34,-29,90,49,'cut_sandstone')
        for X in [-45,-41,-37,-33]:
            b(X,82,35,X+1,87,35,'cyan_stained_glass')
            b(X,82,36,X+1,87,36,'ochre_froglight')
        b(-36,91,38,-30,96,44,'bricks')
        b(-30,92,39,-30,95,43,'smooth_sandstone')
        b(-30,93,41,-30,95,41,'black_concrete')
        p(-30,93,42,'black_concrete')
        for i in range(4):
            b(-37+i,97+i,37+i,-29-i,97+i,45-i,'dark_prismarine')
        p(-33,101,41,'lightning_rod')
        self.label(-29.4,83,40,'旧钟楼   /   修缮中','#ffeeab',.25)

    def skyline(self):
        b, p, f = self.box,self.put,self.floor
        # Perspective silhouettes. The gap behind the north window is kept
        # intentionally clear so the player can see a slice of night sky.
        palette = [('polished_deepslate','light_blue_stained_glass'),
                   ('brown_terracotta','orange_stained_glass'),
                   ('gray_concrete','cyan_stained_glass'),
                   ('light_gray_concrete','glass')]
        for i,(x,width,height) in enumerate([(-57,7,17),(-48,9,12),(-38,8,24),(-28,4,9),
                                              (-6,8,14),(4,7,20),(13,10,12),(25,8,26),
                                              (35,6,21),(43,8,18),(53,5,10)]):
            stone,glass = palette[i%4]
            u,top = x+width-1,79+height
            b(x,80,-58,u,top,-49,stone)
            for y in range(82,top-1,4):
                b(x+1,y,-49,u-1,y+1,-49,glass)
                b(x+1,y,-50,u-1,y,-50,'ochre_froglight')
            if i%3==1:
                b(x+1,top+1,-57,u-1,top+2,-52,stone)
                b(x+2,top+3,-54,x+2,top+6,-54,'iron_bars')
                p(x+2,top+7,-54,'redstone_torch')
        for side in [-1,1]:
            face = side*55
            back = side*59
            for i,(z,h) in enumerate([(-45,14),(-33,20),(-22,11),(-10,17),(3,22),(15,15),(27,12),(39,19),(50,11)]):
                stone,glass=palette[(i+side)%4]
                top=79+h
                b(face,80,z,back,top,z+8,stone)
                for y in range(82,top-1,5):
                    b(face,y,z+1,face,y+1,z+7,glass)
                    b(face+side,y,z+1,face+side,y,z+7,'ochre_froglight')
                b(face,top,z-1,back,top,z+8,'polished_deepslate')
        for x in [-47,-35,-23,-11,11,23,35,47]:
            self.tree(x,55,3)
        # An opaque hedge closes the city road, below the world barriers.
        b(-54,80,59,54,82,59,'oak_leaves[persistent=true]')


def commands():
    world = District()
    for build in [world.groundwork, world.dorm, world.faculty, world.library,
                  world.canteen, world.court, world.exchange, world.gate,
                  world.street, world.skyline]:
        build()
    return world.cmd


def _plan():
    """Resolve the same world-building operations used by the game at foot level."""
    cells = {}
    for command in commands():
        parts=command.split()
        if parts[0] == 'fill':
            x1,y1,z1,x2,y2,z2 = map(int, parts[1:7])
            state=parts[7]
        elif parts[0] == 'setblock':
            x1,y1,z1 = x2,y2,z2 = tuple(map(int,parts[1:4]))
            state=parts[4]
        else:
            continue
        for y in [79,80,81]:
            if min(y1,y2) <= y <= max(y1,y2):
                for x in range(min(x1,x2),max(x1,x2)+1):
                    for z in range(min(z1,z2),max(z1,z2)+1):
                        cells[x,y,z]=state.partition('[')[0]
    return cells


def walkable():
    """Conservative navigation mask. No jumping, opening doors or swimming."""
    tiles = _plan()
    through = {'air','rail','redstone_wire','stone_button','tripwire_hook',
               'azure_bluet','allium','blue_orchid','cornflower','lily_of_the_valley'}
    free = {(x,z) for x in range(-59,60) for z in range(-59,60)
            if tiles.get((x,79,z),'air') != 'air' and
            all(tiles.get((x,y,z),'air') in through for y in (80,81))}
    start = POINTS['dorm'][:2]
    assert start in free
    seen = {start}
    todo = deque([start])
    while todo:
        x,z = todo.popleft()
        for p in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            if p in free and p not in seen:
                todo.append(p)
                seen.add(p)
    return seen


def verify():
    """Check the addresses used by the story, not just the first spawn tile."""
    plan, open_tiles = _plan(), walkable()
    assert len(commands()) <= 4000
    for x in (-60,60):
        for z in range(-60,61):
            assert plan[x,80,z] == plan[z,80,x] == 'stone_bricks'
    for name,(x,z,_) in POINTS.items():
        assert (x,z) in open_tiles, 'Unreachable: '+name
        assert (x+1,z-1) in open_tiles, 'Blocked actor: '+name
    assert (-34,-30) in open_tiles, 'Laundry room cannot be entered'
    for x in range(-12,13):
        assert all((x,z) in open_tiles for z in range(-4,4)), 'Obstructed replay'
        assert plan[x,80,-3] == 'rail'
    for x in range(-22,-17):
        assert plan[x,80,-13] == plan[x,80,-34] == 'redstone_wire'
    assert plan[-27,80,-33] == plan[-27,80,-32] == 'red_bed'
    assert plan[0,80,5] == 'chiseled_stone_bricks' and plan[0,81,5] == 'lever'
    assert 'fill -23 81 -35 -17 81 -34 spruce_slab[type=top]' in commands()
    assert all((x,-17) in open_tiles for x in [-22,-20,-18])
    assert all(plan[x,81,-34] == 'spruce_slab' for x in range(-22,-17))
    assert all((27,z) in open_tiles for z in range(13,21))
    assert all((x,z) in open_tiles for x,z in [(-20,-33),(-20,-12)])
    return len(open_tiles)


if __name__ == '__main__':
    print('PASS: %d commands, %d story points, %d connected tiles.' %
          (len(commands()), len(POINTS), verify()))
