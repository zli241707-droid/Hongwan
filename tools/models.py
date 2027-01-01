"""Original cuboid models for 红丸往事 (Java 1.20.1). No bitmap files needed."""
import json
import math
from zipfile import ZipFile

# Surfaces are references to block atlas sprites resolved by the player's client.
INK = 'black_concrete'
BLACK = 'black_wool'
COAL = 'gray_concrete'
PAPER = 'white_concrete'
WHITE = 'white_wool'
ICE = 'light_blue_wool'
TEAL = 'cyan_wool'
MINT = 'oxidized_copper'
SUN = 'yellow_wool'
TAN = 'stripped_birch_log'
ROSE = 'pink_wool'
PEACH = 'white_terracotta'
BRICK = 'red_terracotta'
RUST = 'orange_terracotta'
CLAY = 'terracotta'
CLARET = 'red_wool'
NAVY = 'blue_terracotta'
BLUE = 'blue_wool'
DENIM = 'cyan_terracotta'
PURPLE = 'purple_terracotta'
BROWN = 'brown_terracotta'
WOOD = 'stripped_spruce_log'
HAIR = 'black_terracotta'
LILAC = 'magenta_terracotta'
SILVER = 'light_gray_wool'
ORANGE = 'orange_wool'
DIRECTIONS = ('north', 'south', 'east', 'west', 'up', 'down')


def pose(angles, shift, scale):
    return {'rotation': list(angles), 'translation': list(shift),
            'scale': [scale] * 3}


def views(gui=1., first=.65, tilt=(14, -22, 6), offset=(-2, 2.6, -1.8),
          icon=(18, -28, 0), third=.48):
    displays = {'gui': pose(icon, (0, 0, 0), gui),
                'ground': pose((0, 0, 0), (0, 3, 0), min(.42, gui * .45)),
                'fixed': pose((0, 180, 0), (0, 0, 0), gui * .85)}
    for side in ('left', 'right'):
        displays['firstperson_' + side + 'hand'] = pose(tilt, offset, first)
        displays['thirdperson_' + side + 'hand'] = pose((65, 22, 0), (0, 2, 0), third)
    return displays


class Model:
    """Coordinates are centred on X=0, Z=0. Y=0 is ground for actors.

    DisplayRenderer applies a further half-turn around Y for item_display.
    Our actors therefore look toward local north (-Z). Held objects look +Z.
    """
    def __init__(self, display=None, actor=False):
        self.actor = actor
        self.display = display if display is not None else views()
        self.boxes = []

    def b(self, colour, x, y, z, u, v, w):
        self.boxes.append((colour, x, y, z, u, v, w))

    def face(self, colour, left, bottom, width, height, depth=-4.05, thickness=.13):
        self.b(colour, left, bottom, depth-thickness, left+width, bottom+height, depth+.015)

    def finish(self, height=None):
        textures = {}
        blocks = []
        lower = min(q[2] for q in self.boxes)
        upper = max(q[5] for q in self.boxes)
        def xy(x,y,z):
            return [round(x+8, 4),
                    round(-8+(y-lower)*height/(upper-lower), 4)
                    if height is not None else round(y+8, 4), round(z+8, 4)]
        for colour,x,y,z,u,v,w in self.boxes:
            tag = textures.setdefault(colour, 't%d' % len(textures))
            face = {'uv': [2,2,14,14], 'texture': '#'+tag}
            blocks.append({'from': xy(x,y,z), 'to': xy(u,v,w),
                           'faces': {d: face for d in DIRECTIONS}})
        palette = {t: 'minecraft:block/'+name for name,t in textures.items()}
        palette['particle'] = '#t0'
        return {'ambientocclusion': False, 'gui_light': 'side', 'textures': palette,
                'display': self.display, 'elements': blocks}


# Coat, trim, bottoms, footwear, haircut colour, highlight, cut, accessory, height.
# In model units, 16 = 1 block.
CAST = {
    2001: (WHITE, ICE, TEAL, WHITE, BROWN, WOOD, 'long', 'clip', 29.25),
    2002: (TEAL, WHITE, DENIM, BROWN, INK, BLACK, 'pony', 'satchel', 29.9),
    2003: (LILAC, ROSE, NAVY, ROSE, HAIR, BROWN, 'bob', 'phones', 29.3),
    2004: (DENIM, SUN, COAL, WHITE, BLACK, COAL, 'short', 'scarf', 30),
    2005: (RUST, TAN, BROWN, CLARET, HAIR, BROWN, 'braid', 'beret', 29.4),
    2006: (MINT, WHITE, COAL, BLACK, INK, COAL, 'wave', 'hood', 30.25),
    2007: (SUN, CLARET, DENIM, BLUE, BROWN, RUST, 'short', 'cap', 30.5),
    2008: (NAVY, SILVER, BLACK, COAL, INK, BLACK, 'longfringe', 'glasses', 29.65),
    2009: (PURPLE, WHITE, COAL, BROWN, HAIR, BROWN, 'bun', 'badge', 30.35),
    2010: (BLACK, SUN, NAVY, WHITE, BROWN, TAN, 'wave', 'chain', 29.85),
    2011: (BROWN, SILVER, COAL, BLACK, HAIR, BROWN, 'quiff', 'plaid', 24.8),
    2014: (BLACK, COAL, COAL, BLACK, HAIR, BROWN, 'quiff', 'tee', 24.8)
}


def actor(number):
    coat, trim, pants, shoes, hair, glint, cut, detail, height = CAST[number]
    if cut == 'quiff':
        return hongwan(detail == 'tee', height)
    m = Model(views(.465, .34, icon=(8, 155, 0), third=.3), actor=True)
    b, f = m.b, m.face
    skin = PEACH
    skirt = number in (2001, 2003, 2005, 2009)
    # Side-by-side sneakers with edge piping; hands, cuffs and two shoulder seams.
    for sign in (-1, 1):
        x = sign*1.79
        dz = -.38 if sign == 1 else .15
        b(PAPER, x-1.62,0,-2.62+dz, x+1.62,.46,1.52+dz)
        b(shoes, x-1.59,.46,-2.52+dz, x+1.59,1.88,1.47+dz)
        b(trim, x-.89,1.52,-2.55+dz, x+.89,1.93,-1.69+dz)
        b(PAPER if skirt else pants,x-1.37,1.88,-1.39+dz,x+1.37,5.67,1.4+dz)
        b(skin if skirt else pants,x-1.46,5.67,-1.5+dz,x+1.46,10.4,1.54+dz)
        if skirt:
            b(trim,x-1.41,4.33,-1.43+dz,x+1.41,4.9,1.43+dz)
        arm = sign*5.13
        sleeve = 12.6
        b(coat,arm-1.54,sleeve,-1.9,arm+1.54,18.91,1.9)
        b(trim,arm-1.58,sleeve-.76,-1.93,arm+1.58,sleeve,1.93)
        b(skin,arm-1.29,9.52,-1.59,arm+1.29,sleeve-.76,1.59)
        b(skin,arm-sign*.76-.5,9.95,-2.08,arm-sign*.76+.5,11.64,-1.59)
    if skirt:
        b(pants,-4.05,7.77,-2.57,4.05,11.65,2.54)
        b(trim,-4.07,8.1,-2.61,4.07,8.57,2.58)
        for x in (-2.74,-.97,.97,2.74):
            f(DENIM if pants == TEAL else COAL,x-.18,8.59,.36,2.45,-2.57)
    else:
        b(pants,-3.4,9.12,-2.08,3.4,10.71,2.09)
    b(coat,-3.64,10.29,-2.27,3.64,19.17,2.27)
    b(trim,-3.7,10.41,-2.31,3.7,11.02,2.31)
    b(skin,-1.81,19.04,-1.53,1.81,20.8,1.53)
    f(trim,-1.95,17.75,3.9,1.45,-2.27)
    f(trim,-1.15,16.79,2.3,1.03,-2.27)
    f(trim,-.24,11.05,.48,5.8,-2.27)
    for y in (12.46,14.24,16.02):
        f(SILVER if trim != SILVER else INK,-.21,y,.42,.42,-2.42)
    f(trim,-3.1,14.74,1.83,.42,-2.27)
    # Head, ears and offset irises. Narrow relief plates avoid coplanar surfaces.
    b(skin,-4.26,19.68,-4.05,4.26,27.74,3.61)
    for sign in (-1, 1):
        b(skin,sign*4.39-.53,21.41,-1.71,sign*4.39+.53,23.86,.92)
        x = sign*1.99
        f(PAPER,x-1.06,22.42,2.12,1.59)
        f(INK,x-.64,22.44,1.29,1.87,-4.2)
        f(HAIR,x-.6,22.42,1.18,.52,-4.33)
        f(WHITE,x-.52,23.61,.44,.46,-4.34)
        f(hair,x-1.03,24.67,2.07,.43)
        if number <= 2005:
            f('pink_terracotta',sign*3-.56,21.71,1.1,.4)
            f(hair,x-1.03,23.97,2.07,.28,-4.21)
    f(BRICK,-.77,20.92,1.54,.37)
    if number in (2001,2003,2006,2007):
        f(BRICK,.76,21.23,.38,.38)
    # Back hair and cut-specific silhouette.
    b(hair,-4.61,22.17,3.32,4.61,27.9,4.53)
    b(hair,-4.76,26.14,-4.41,4.76,28.57,4.43)
    b(hair,-4.16,28.57,-3.77,4.16,29.14,3.71)
    for side in (-1, 1):
        b(hair,side*4.19-.54,23.41,-4.29,side*4.19+.54,26.6,3.69)
    bangs = {'short': (2,1,2,0,1,1), 'pony': (2,1,0,0,1,2), 'bob':(1,1,1,1,1,2),
             'longfringe': (2,2,2,1,1,1), 'bun':(2,1,0,0,0,1), 'wave':(1,0,1,1,2,2)}
    for i, fringe in enumerate(bangs.get(cut,(2,1,1,0,1,2))):
        x = -4.29+i*1.43
        f(hair,x,26.65-fringe*.96,1.43,.87+fringe*.96,-4.42,.26)
        if i in (1,2,4):
            f(glint,x+.08,27.09-.18*(i%2),.95,.41,-4.69)
    if cut in ('long','bob','braid'):
        end = {'long':13.84,'bob':19.37,'braid':17.22}[cut]
        b(hair,-4.38,end,2.69,4.38,23.44,4.56)
        for side in (-1,1):
            x = side*4.06
            b(hair,x-.69,end+1.3,-4.53,x+.69,25.7,-2.39)
            f(glint,x-.27,end+2.46,.47,4.28,-4.53)
        if cut == 'braid':
            for i in range(5):
                x = 3.62+i%2*.63
                b(hair,x-1.05,18.23-i*1.39,-4.19,x+1.05,19.83-i*1.39,-2.6)
            b(CLARET,2.93,11.8,-4.29,4.87,12.89,-2.5)
    if cut in ('pony','bun'):
        b(hair,-2.27,25.12,4.25,2.28,29.42,7.61)
        b(trim,-2.34,26.07,4.36,2.35,27.02,7.72)
        if cut == 'pony':
            b(hair,-1.97,17.14,4.81,1.97,25.2,7.63)
            b(glint,-1.89,15.53,5.07,1.86,17.16,7.33)
    if cut == 'wave':
        for i,h in enumerate((.35,1.19,.72,1.5,.59)):
            b(hair if i!=2 else glint,-3.79+i*1.51,29.11,-2.86,-2.29+i*1.51,29.14+h,1.7)
    # Some details stay visible from behind, important on walking shots.
    if detail == 'clip':
        f(SUN,-4.46,24.41,1.76,.57,-4.77)
        f(WHITE,-4.46,25.07,1.76,.41,-4.77)
    elif detail == 'satchel':
        for i in range(8):
            f(BROWN,2.58-.79*i,18.2-.96*i,1.06,1.01,-2.65)
        b(WOOD,-5,8.73,-3.92,-.74,12.29,-2.82)
        f(SUN,-3.44,10.27,1.02,.67,-3.92)
    elif detail == 'phones':
        b(ROSE,-5.51,29.09,-.99,5.51,29.77,1.07)
        for s in (-1,1):
            x=s*5.26
            b(ROSE,x-.43,23,-.94,x+.43,29.2,1)
            b(PURPLE,x-.65,21,-2.49,x+.65,25.13,1.59)
            b(ROSE,x-.72,22,-2.52,x+.72,24.13,1.61)
    elif detail == 'scarf':
        b(SUN,-3.26,18.04,-3.12,3.26,19.83,3.22)
        b(SUN,1.25,13.03,-3.23,3.08,18.06,-2.65)
        f(CLARET,1.25,13.6,1.83,.54,-3.23)
    elif detail == 'beret':
        b(CLARET,-4.45,27.72,-4.79,4.95,29.42,4.77)
        b(CLARET,-2.75,29.42,-4.13,4.56,30.29,4.22)
        b(HAIR,.85,30.29,-.59,1.79,30.86,.37)
        f(SUN,2.26,28.05,1.12,1.07,-4.8)
    elif detail == 'hood':
        b(coat,-3.31,15.58,2.19,3.31,19.57,3.94)
        for x in (-1.33,1.03):
            f(WHITE,x,14.58,.37,3.56,-2.49)
    elif detail == 'cap':
        b(CLARET,-4.95,26.75,-4.89,4.95,29.69,4.61)
        b(CLARET,-4.54,26.62,-7.17,4.54,27.31,-4.8)
        f(WHITE,-.91,27.45,1.83,1.73,-4.89)
    elif detail in ('glasses', 'badge'):
        for x in (-3.71,.41):
            for y in (22.13,24.37):
                f(COAL,x,y,3.28,.28,-4.61)
            for a in (x,x+3):
                f(COAL,a,22.41,.28,1.96,-4.61)
        f(COAL,-.44,23.42,.89,.26,-4.61)
        if detail == 'badge':
            f(WHITE,1.17,13.23,1.97,2.21,-2.52)
            f(TEAL,1.17,14.71,1.97,.73,-2.68)
    elif detail == 'chain':
        for i in range(-3,4):
            f(SUN,.8*i-.45,15.6+abs(i)*.94,.9,1.03,-2.55)
    return m.finish(height)


# Portrait geometry is authored in model coordinates. No photographs or skin
# textures are read at build time. +X is the viewer's left in a front view.
TAUPE = 'light_gray_terracotta'
MOCHA = 'gray_terracotta'
FLEECE = 'gray_wool'


def quiff(m, top, z, tousled):
    # A dark undercut, chestnut side sweep and the bent little tip of the top lock.
    b = m.b
    b(HAIR,-4.37,top-.34,z,4.37,top+.47,3.21)
    b(HAIR,-3.79,top+.46,z+.27,3.73,top+1.13,2.88)
    b(BROWN,-2.93,top+1.11,z+1.02,-.55,top+1.49,.55)
    b(HAIR,-.96,top+1.08,z+.19,1.62,top+1.88,1.68)
    b(HAIR,.43,top+1.8,z+.47,1.94,top+2.35,.63)
    b(BROWN,1.22,top+2.32,z+.61,2.79,top+2.76,-.42)
    b('brown_wool',2.36,top+1.99,z+.69,3.11,top+2.64,-1.12)
    b(BROWN,1.75,top+.45,z+.07,3.75,top+.95,-1.46)
    if tousled:
        # Loose fringe above the plaid collar, swept away in the dorm close-up.
        for x,y,w in [(-3.22,-.44,1.24),(-2.27,-1.16,.77),(-1.51,-.64,1.66),
                      (.1,-.99,1.53),(1.62,-1.32,.79),(2.4,-.78,1.29)]:
            b(HAIR,x,top+y,z-.32,x+w,top+.2,z+.13)
        b(BROWN,-1.5,top+.18,z-.44,1.22,top+.57,z+.07)


def expression(m, eye, z, selfie, red=False):
    # The relaxed selfie has lower eyelids and one upturned mouth corner.
    f = m.face
    for s in (-1,1):
        cx = s*2.08
        f(HAIR,cx-1.02,eye+1.13,2.07,.52,z)
        f(HAIR,cx-s*.96-.34,eye+.93,.68,.44,z-.035)
        f(BROWN,cx+s*1.05-.36,eye+.98,.72,.31,z-.04)
        if selfie:
            f(HAIR,cx-1.02,eye-.07,2.04,.51,z)
            f(INK,cx-.59,eye-.10,1.08,.48,z-.14)
            f(BRICK if red else CLAY,cx-.72,eye-.36,1.44,.26,z)
        else:
            f(PAPER,cx-.96,eye-.18,1.92,.71,z)
            f(INK,cx-.53,eye-.19,1.11,.88,z-.14)
            f(HAIR,cx-1.09,eye+.44,2.18,.25,z-.17)
            f(WHITE,cx-.36,eye+.11,.27,.25,z-.29)
        f(MOCHA if red else TAUPE,s*.66-.18,eye-1.42,.36,.26,z-.57)
        for x,y in ((1.94,-2.83),(2.21,-2.58),(1.08,-1.94),(.59,-1.88)):
            f(MOCHA if red else TAUPE,x*s-.12,eye+y,.24,.25,z)
    f(BRICK if red else PEACH,-.79,eye-1.44,1.58,.76,z,.57)
    f(HAIR if red else BRICK,-1.43,eye-2.62,2.89,.5,z)
    f(BROWN if red else 'pink_terracotta',-.87,eye-2.84,1.76,.21,z)
    if selfie:
        f(HAIR if red else BRICK,-1.88,eye-2.28,.54,.4,z-.04)
        f(BROWN if red else BRICK,1.39,eye-2.68,.36,.24,z-.04)
    for x in (-.65,-.21,.34):
        f(MOCHA if red else TAUPE,x,eye-3.15,.28,.24,z)


def plaid(m):
    # Crossed woven bands run around the sleeves and continue around the back.
    b, f = m.b, m.face
    b(TAUPE,-3.78,7.35,-1.87,3.78,13.96,2.14)
    b(BLACK,-1.42,7.52,-2.16,1.42,14.02,1.36)
    for x in (-3.1,-1.09,1.09,3.1):
        b(MOCHA,x-.34,7.4,2.14,x+.34,13.92,2.23)
    for y in (7.85,10.36,12.82):
        b(BROWN,-3.75,y,2.22,3.75,y+.82,2.29)
        b(SILVER,-3.73,y+.83,2.17,3.73,y+1.01,2.25)
    for s in (-1,1):
        x,arm = s*2.59,s*5.24
        b(TAUPE,x-1.25,7.42,-2.28,x+1.25,13.82,-1.82)
        b(TAUPE,arm-1.52,8.71,-1.85,arm+1.52,13.75,1.84)
        b(FLEECE,arm-1.5,8.17,-1.91,arm+1.5,8.71,1.91)
        f(MOCHA,x-.46,7.48,.92,6.28,-2.28)
        f(MOCHA,arm-.55,8.72,1.1,5.01,-1.85)
        for y in (7.85,10.36,12.82):
            f(BROWN,x-1.25,y,2.5,.82,-2.42)
            f(MOCHA,x-.46,y,.92,.82,-2.56)
            f(SILVER,x-1.25,y+.83,2.5,.16,-2.42)
        for y in (9.17,11.52):
            b(BROWN,arm-1.55,y,-2.05,arm+1.55,y+.82,1.98)
            f(MOCHA,arm-.55,y,1.1,.82,-2.05)
            b(SILVER,arm-1.56,y+.79,-2.08,arm+1.56,y+.97,1.99)
        b(FLEECE,s*2.13-.65,12.93,-2.82,s*2.13+.65,14.29,2.68)
        b(SILVER,s*2.57-.8,13.57,-2.87,s*2.57+.8,14.37,.84)
        f(COAL,s*1.5-.19,7.61,.38,5.44,-2.69)
        f(SILVER,s*1.83-.12,10.4,.24,2.8,-2.86)
        f('light_gray_concrete',s*1.83-.22,10.29,.44,.57,-3)
    # Rolled hood, charcoal zip placket and small metal pull.
    b(FLEECE,-3.19,11.51,2.32,3.19,14.35,3.69)
    b(COAL,-2.52,11.07,2.37,2.52,11.51,3.29)
    f(INK,-.29,7.57,.58,5.97,-2.16)
    f('iron_block',-.21,11.82,.42,.82,-2.34)


def hongwan(tee,height):
    display=views(.54,.34,icon=(6,166,0),third=.3)
    display['gui']['translation']=[0,1.65,0]
    m=Model(display,actor=True)
    b,f=m.b,m.face
    for s in (-1,1):
        x,arm = s*1.81,s*5.24
        b(COAL,x-1.51,1.44,-1.62,x+1.51,8.17,1.49)
        b(WHITE,x-1.65,0,-2.69,x+1.65,.45,1.62)
        b(BLACK,x-1.62,.45,-2.51,x+1.62,1.59,1.54)
        b(SILVER,x-1.12,1.56,-2.49,x+1.13,1.72,-1.68)
        b(PEACH,arm-1.29,6.51,-1.62,arm+1.29,11.47 if tee else 8.35,1.54)
        b(PEACH,arm-s*.77-.49,6.95,-2.08,arm-s*.77+.49,8.1,-1.62)
        if tee:
            b(BLACK,arm-1.51,11.08,-1.86,arm+1.51,13.8,1.82)
            b(INK,arm-1.54,10.76,-1.92,arm+1.54,11.08,1.92)
            for i in range(5):
                f(BROWN,arm-1+.43*i,8.03+(i%2)*.97,.27,.74,-1.62)
    b(COAL,-3.43,6.91,-1.76,3.43,8.07,1.77)
    b(PEACH,-1.68,13.44,-1.73,1.68,15.21,1.72)
    if tee:
        b(BLACK,-3.78,7.69,-2.23,3.78,14,2.14)
        b(INK,-3.81,7.35,-2.26,3.81,7.69,2.19)
        f(INK,-1.95,13.18,3.9,.82,-2.23)
        f(PEACH,-1.46,13.61,2.92,.39,-2.39)
        f(INK,-1.11,12.85,2.22,.36,-2.23)
    else:
        plaid(m)
    # Broader cheeks, a narrower jaw and close-trimmed sideburns.
    b(PEACH,-4.26,14.84,-4.04,4.26,21.52,3.57)
    b(PEACH,-3.56,14.1,-4.01,3.56,14.84,3.21)
    b(HAIR,-4.33,16.98,3.29,4.33,21.27,4.14)
    for s in (-1,1):
        b(PEACH,s*4.41-.53,16.03,-1.74,s*4.41+.53,18.4,.97)
        b(HAIR,s*4.08-.43,18.3,-3.23,s*4.08+.43,21.51,3.34)
        b(HAIR,s*4.14-.25,16.97,-3.21,s*4.14+.25,18.39,-2.11)
        f(HAIR,s*3.91-.33,19.66,.66,1.84,-4.05)
    expression(m,18.09,-4.04,tee)
    quiff(m,21.47,-4.31,not tee)
    return m.finish(height)


def puff():
    m = Model(views(.95, .66, icon=(9, 163, 0)))
    b,f=m.b,m.face
    b(CLARET,-4.74,-5.33,-4.59,4.74,4.76,4.59)
    b(CLARET,-5.48,-3.89,-3.68,5.48,3.89,3.68)
    b(CLARET,-3.76,-3.91,-5.51,3.76,3.91,5.51)
    expression(m,.41,-5.51,True,red=True)
    quiff(m,4.44,-4.71,False)
    f(ICE,-4.47,-.4,.82,1.52,-4.61)
    f(ICE,-4.28,1.1,.43,.55,-4.61)
    f(SUN,3.23,3.07,.44,1.26,-5.56)
    f(SUN,3.91,2.83,.92,.43,-4.69)
    return m.finish()


def phone():
    m = Model(views(.96,.76,(-9,-17,-6),(-2,3.25,-2.66),(6,-14,-5)))
    b=m.b
    b(INK,-3.83,-7,-.54,3.83,7,.54)
    for x in (-3.94,3.6):
        b(COAL,x,-6.54,-.52,x+.34,6.54,.53)
    b(BLACK,-3.4,-7.2,-.52,3.4,7.2,.52)
    b(BLACK,-3.48,-6.31,.54,3.48,6.29,.62)
    b(SILVER,-.8,6.55,.54,.8,6.72,.67)
    b(COAL,-1.16,-6.49,.62,1.16,-6.27,.71)
    b(SILVER,3.94,1.54,-.26,4.11,3.44,.23)
    # Two stacked chat chips and the three-dot typing indicator.
    b(WHITE,-2.98,2.7,.62,1.86,4.7,.72)
    b(WHITE,-2.98,2.27,.62,-2.37,2.7,.72)
    b(COAL,-2.44,3.44,.72,.95,3.83,.81)
    b(TEAL,-1.67,-.41,.62,2.96,1.64,.72)
    b(TEAL,2.26,-.84,.62,2.96,-.41,.72)
    b(WHITE,-1.13,.5,.72,2.03,.88,.81)
    for x in (-2.61,-1.68,-.75):
        b(SUN,x,-3.06,.62,x+.52,-2.49,.75)
    b(COAL,-3.35,3.72,-.73,-1.38,6.39,-.54)
    b(INK,-3.04,4.57,-.91,-1.69,5.95,-.73)
    b(ICE,-2.77,5.36,-.99,-2.26,5.76,-.91)
    return m.finish()


def hand():
    # Wrist extends towards the camera; dark pixel tufts on the top surface.
    m = Model(views(.84,.86,(15,29,-12),(-1.76,1.66,-2.52),(58,16,2),.35))
    b=m.b
    b(CLAY,-2.87,-2.34,-5.54,2.89,2.05,6.94)
    b(CLARET,-3.19,-2.68,3.89,3.26,2.38,9.1)
    b(WHITE,-3.23,-2.73,4.34,3.3,2.4,5.19)
    b(PEACH,-3.14,-2.17,-6.07,3.19,2.2,-1.4)
    for i,z in enumerate((-7.4,-7.9,-7.66,-7.2)):
        x=-3.16+1.59*i
        b(PEACH,x,-1.89,z,x+1.51,2.11,-5.99)
        b(CLAY,x+.15,1.58,z-.08,x+1.27,2.04,z)
    b(PEACH,-4.08,-1.77,-4.3,-3.12,1.62,-1.34)
    for i in range(20):
        x = -2.39+i%5*1.02 + .34*((i//5)%2)
        z = -4.85+2.1*(i//5) + (.51 if i%2 else 0)
        y = 2.2 if z < -1.4 else 2.05
        b(HAIR if i%3 else BROWN,x,y,z,x+.34,y+.2,z+1.13)
        if i%3 != 2:
            b(HAIR,x+.23,y+.2,z+.61,x+.53,y+.52,z+1.22)
    return m.finish()


def gift():
    m=Model(views(.88,.68,(22,-20,7)))
    b=m.b
    b(TEAL,-5.08,-5.4,-4.55,5.08,2.04,4.55)
    b(MINT,-5.51,2.04,-4.95,5.51,3.71,4.95)
    b(TAN,-.83,-5.43,-4.61,.83,2.05,4.61)
    b(TAN,-5.16,-5.45,-.83,5.16,2.06,.83)
    b(SUN,-.92,2.04,-5.02,.92,3.8,5.02)
    b(SUN,-5.59,2.04,-.91,5.59,3.82,.91)
    for s in (-1,1):
        x = s*2.18
        b(SUN,x-1.41,4.97,-.89,x+1.41,5.77,.89)
        b(SUN,s*3.23-.36,3.82,-.88,s*3.23+.36,4.97,.88)
    b(ORANGE,-.97,3.84,-1.08,.97,5.29,1.08)
    b(PAPER,1.5,.3,4.64,4.35,2.13,4.8)
    b(BRICK,1.76,1.17,4.8,3.83,1.55,4.9)
    return m.finish()


def documents(receipt=False):
    m=Model(views(1.05,.69,(-13,-22,-8),(-2,2.86,-2.61),(9,-11,-7)))
    b=m.b
    if receipt:
        b(WHITE,-3.68,-6.24,-.12,3.68,6.3,.12)
        for i in range(7):
            b(WHITE,-3.49+i,-6.7,-.11,-2.93+i,-6.24,.11)
        b(COAL,-2.57,4.67,.12,2.57,5.57,.22)
        for i in range(4):
            y=3.15-1.34*i
            b(DENIM,-2.96,y,.12,-.74+(i%3)*.58,y+.38,.24)
            b(COAL,1.62,y,.12,2.95,y+.38,.24)
        b(RUST,-2.94,-2.59,.12,2.94,-1.96,.25)
        for i in range(11):
            b(INK,-2.77+i*.52,-5.31,.12,-2.58+i*.52+.17*(i%2),-3.48,.23)
    else:
        b(TEAL,-5.26,-6.46,-.77,4.82,5.86,-.43)
        b(SILVER,-4.84,-6.04,-.43,5.23,5.53,.05)
        b(PAPER,-4.98,-5.78,.05,4.68,6.14,.33)
        b(COAL,-1.76,5.21,.33,1.76,6.69,.72)
        b(SILVER,-1.15,5.61,.72,1.15,6.14,.85)
        b(TEAL,-3.87,3.04,.33,2.29,4.08,.43)
        for i in range(5):
            b(DENIM,-3.85,1.17-i*1.26,.33,3.64-(i%3)*1.35,1.65-i*1.26,.46)
        b(CLARET,1.96,-4.63,.46,3.74,-2.98,.56)
        b(WHITE,2.41,-4.19,.56,3.32,-3.43,.66)
    return m.finish()


def umbrella():
    m=Model(views(.69,.55,(-5,0,-14),(-1,2,-2),(11,0,-34)))
    b=m.b
    b(COAL,-.41,-10,-.39,.41,8.79,.39)
    for i in range(4):
        depth=1.24+i*.62
        y=-8.36+i*3.29
        b(TEAL,-depth,y,-depth,depth,y+3.29,depth)
        b(ICE,-depth-.08,y,-.58,depth+.08,y+3.28,.58)
        b(MINT,-.57,y,-depth-.09,.57,y+3.28,depth+.09)
    b(SUN,-2.66,-.96,-2.7,2.66,.34,2.7)
    b(BROWN,-.61,6.59,-.57,.61,9.11,.57)
    b(BROWN,-.55,9.11,-.57,3.68,10.23,.57)
    b(BROWN,2.58,7.54,-.57,3.68,9.11,.57)
    return m.finish()


def books():
    m=Model(views(.77,.61))
    b=m.b
    b(BROWN,-5.8,-5,-4.5,5.8,-4,4.5)
    for i,col in enumerate((TEAL,SUN,RUST,NAVY,ROSE)):
        x=-4.88+i*2
        h=3.6+(.87 if i%2 else 0)+.36*i
        b(col,x,-4,-3.87,x+1.81,h,3.89)
        b(TAN,x+.23,h,-3.44,x+1.57,h+.11,3.46)
        b(WHITE,x+.11,h-1.36,3.89,x+1.67,h-.85,4)
    for s in (-1,1):
        x,z=s*5.56,s*4.45
        b(WOOD,x-.38,-4,-4.48,x+.38,1.62,4.48)
        b(WOOD,-5.97,-4,z-.36,5.97,1.5,z+.36)
        b(BROWN,-6.19,1.62,z-.51,6.19,2.51,z+.51)
    b(TAN,-2,-3.26,4.82,2,-.43,4.99)
    b(BROWN,-1.3,-1.92,4.99,1.3,-1.36,5.13)
    return m.finish()


def basketball():
    m=Model(views(1.59,1.07,(21,-23,13),(-2.3,2.8,-2.93),(12,-16,13),.85))
    b=m.b
    # Three pairs of stepped faces and dark inlaid seams on every side.
    b(ORANGE,-3.06,-3.06,-3.06,3.06,3.06,3.06)
    for sign in (-1,1):
        a, c=sorted((sign*3.04,sign*3.72))
        e, f=sorted((sign*3.72,sign*3.84))
        b(ORANGE,-2.22,-2.22,a,2.22,2.22,c)
        b(ORANGE,a,-2.22,-2.22,c,2.22,2.22)
        b(ORANGE,-2.22,a,-2.22,2.22,c,2.22)
        b(INK,-.21,-2.23,e,.21,2.23,f)
        b(INK,-2.23,-.21,e,2.23,.21,f)
        b(INK,e,-.21,-2.23,f,.21,2.23)
        b(INK,e,-2.23,-.21,f,2.23,.21)
        b(INK,-.21,e,-2.23,.21,f,2.23)
        b(INK,-2.23,e,-.21,2.23,f,.21)
        for normal in (-1,1):
            z1,z2=sorted((normal*3.72,normal*3.83))
            x=1.37*sign
            b(INK,x-.19,-1.03,z1,x+.19,1.03,z2)
            for side in (-1,1):
                y1,y2=sorted((.99*side,2.19*side))
                b(INK,x+.41*sign-.19,y1,z1,x+.41*sign+.19,y2,z2)
    return m.finish()


def generate():
    """Return resource-pack-relative JSON files as UTF-8 bytes, without pack.mcmeta."""
    models={1001:phone(),1002:hand(),1003:gift(),1004:documents(),1005:documents(True),
            1006:umbrella(),1007:books(),2012:puff(),2013:basketball()}
    models.update((key, actor(key)) for key in CAST)
    # Predicate thresholds need explicit upper bounds to restore plain paper in unused ranges.
    plain={'parent':'minecraft:item/generated','textures':{'layer0':'minecraft:item/paper'}}
    overrides=[]
    out={}
    def add(key, payload):
        out[key] = json.dumps(payload, separators=(',',':'), allow_nan=False).encode('utf-8')
    add('assets/hongwan/models/item/plain.json', plain)
    for key in sorted(models):
        model = models[key]
        validate(model)
        add('assets/hongwan/models/item/%s.json'%key, model)
        overrides.append({'predicate':{'custom_model_data':key},'model':'hongwan:item/%s'%key})
        if key+1 not in models:
            overrides.append({'predicate':{'custom_model_data':key+1},'model':'hongwan:item/plain'})
    add('assets/minecraft/models/item/paper.json',dict(plain,overrides=overrides))
    return out


def validate(model):
    for b in model['elements']:
        for lo,hi in zip(b['from'],b['to']):
            if not (-16<=lo<hi<=32):
                raise ValueError('Illegal element extent: '+str(b))
        assert set(b['faces'])==set(DIRECTIONS)
        for face in b['faces'].values():
            assert face['texture'][1:] in model['textures']
            assert all(0 <= value <=16 for value in face['uv'])
    for transform in model['display'].values():
        assert all(0 < s <= 4 for s in transform['scale'])
        assert all(math.isfinite(v) and abs(v) <= 80 for v in transform['translation'])


def verify(jar):
    """Use only zip directory entries. Do not extract or embed any official asset."""
    models=generate()
    with ZipFile(jar) as client:
        paths=set(client.namelist())
    names=set()
    n=0
    for file,content in models.items():
        model=json.loads(content)
        for tex in model['textures'].values():
            if tex.startswith('#'):
                continue
            names.add(tex)
            assert 'assets/minecraft/textures/'+tex.split(':')[1]+'.png' in paths, tex
        n+=len(model.get('elements',[]))
    print('PASS %s files, %s original cuboids, %s vanilla texture keys'%(len(models),n,len(names)))


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--verify',required=True,help='path to the 1.20.1 client or extra jar')
    verify(p.parse_args().verify)
