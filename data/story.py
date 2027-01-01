"""剧情的可编辑原稿。每个节点的编号同时是存档键，不要在发版后改名。"""
from pathlib import Path

rows = []
chapters = {}
guard = ''
def branch(key=''):
    """+key uses the second choice, -key the first, empty rejoins the branches."""
    global guard
    if key:
        assert key[0] in '+-' and any(r[0]==key[1:] and r[13] for r in rows)
    guard=key
def scene(ch, name, place, light, start='', actors=''):
    global current
    current = (ch, name, place, str(light), start, actors)
    chapters[ch] = name

def step(key, mode, goal='', at='', who='', line='', a='', b='', fx='', seconds=0, item=''):
    ch, name, place, light, start, actors = current
    warp = start if not rows or rows[-1][1:5] != [ch,name,place,light] else ''
    cols = [key,ch,name,place,light,warp,actors,mode,at,goal,who,line,a,b,fx,str(round(seconds*20)),item,guard]
    assert len(cols) == 18 and all('|' not in x and '\n' not in x for x in cols),key
    assert not any(r[0]==key for r in rows),key
    rows.append(cols)

def walk(k,at,g,item='',fx=''):
    step(k,'walk',g,at,fx=fx,item=item)
def act(k,at,g,a,item='',fx=''):
    step(k,'act',g,at,a=a,item=item,fx=fx)
def talk(k,who,line,a='继续',fx='',item=''):
    step(k,'say',who+' · 对话',who=who,line=line,a=a,fx=fx,item=item)
def phone(k,who,line,a='下一条',b='',fx=''):
    step(k,'choice' if b else 'phone','手机 · '+who,who=who,line=line,a=a,b=b,fx=fx)
def auto(k,fx,sec,who='',line='',g=''):
    step(k,'auto',g,who=who,line=line,fx=fx,seconds=sec)
def thread(prefix, lines):
    for j,text in enumerate(lines.strip().splitlines()):
        who,line,*buttons=text.split(' / ')
        phone(prefix+str(j+1),who,line,*buttons)
def chat(prefix, lines):
    for j,text in enumerate(lines.strip().splitlines()):
        who,line,*buttons=text.split(' / ')
        talk(prefix+str(j+1),who,line,*buttons)

scene('00','零格','美国 · 交换生宿舍 02:17',18000,'dorm')
step('zero','walk','找到红丸，拿走他的手机','self','寝室群 · 文翰','谁离红丸近？快把他手机收了，他又要表白了！',fx='zero')
step('find','act','找到红丸，拿走他的手机','self','寝室群 · 方阳','你那边显示几格？','',fx='select')
auto('found','found',2.5,'物品栏','已取得任务物品 · 红丸的手机','目标距离 0 格')
phone('mine','方阳','红丸，你自己接的什么任务？','抽象。')
phone('history','红丸','抽象。','打开聊天记录')
auto('rewind','rewind',2.5,'','九月 · 第一次点名','01    真心话 / 大冒险')

scene('01','真心话 / 大冒险','榆园大学 · 大一上',1000,'gate','li@room')
walk('roll','room','赶在点名前到东楼教室')
chat('seat','''
陶安然 / 这里！书包是我的。给你留的位子。 / 坐到她旁边
红丸 / 你怎么知道我会迟到？
陶安然 / 你每天早上都在群里问“老师来了吗”。 / 把笔记本翻开
陶安然 / 最后一排听不清。等会儿把你的笔记借给我行吗？
''')
act('notes','room','抄完最后一页笔记','撕下副页')
walk('copy','library','去图书馆复印两份','课堂笔记')
act('print','library','复印机里夹着一张纸条','展开纸条','课堂笔记','paper')
talk('doodle','陶安然 · 纸条','谢谢班长。顺便，第七行是“抽样”，你抄成“抽象”了。','把纸条夹进书里')
scene('01','真心话 / 大冒险','大一上 · 十月校运会',3700,'court','li@court')
talk('race','陶安然','男子四乘一百集合了。班长，咱们班的第三棒呢？')
talk('third','红丸','就是我啊。','接过接力棒')
talk('third2','陶安然','那好。我站在交接区，你认准我手里的红旗。')
auto('whistle','start',3,'裁判','各就位……','接力赛 · 第三棒')
walk('relay1','park','沿樱花街跑向交接区','接力棒','relay')
walk('relay2','gate','冲到南门红旗下','接力棒','relay')
act('relay3','gate','把接力棒交给下一棒','交棒','接力棒','handin')
talk('track','裁判','这位同学，你跑的是直线。跑道已经拐弯了。')
phone('lost','陶安然','我举着旗子从球场一路追到南门，你回个头行吗？','停下来等她')
auto('flag','flag',4,'陶安然','哎——班长！')
talk('photo1','陶安然','别动，拍张照。你刚才那么认真，后面看台都站起来了。','接过照片')
phone('caption','陶安然','照片发班级相册吗？我可以帮你裁掉后面的裁判。','留着裁判','裁掉裁判')
phone('caption2','红丸','他是唯一跟上我的人。~裁掉吧。看上去就像我在领跑。','给照片加星标')

scene('01','真心话 / 大冒险','大一上 · 十一月小雨',11200,'library','li@canteen')
walk('rain','canteen','把笔记送去食堂避雨的地方','订正后的笔记','rain')
talk('rain2','陶安然','你身上怎么湿透了？')
talk('rain3','红丸','把伞给书了。')
talk('rain4','陶安然','那你跟书都往我这边站一点。走吧。','一起撑伞')
walk('umbrella','gate','共用一把伞，走到校门','蓝格伞','follow')
talk('bus','陶安然','明早别迟到。我有个展示，讲得烂你也得鼓掌。','答应她','clear')
scene('01','真心话 / 大冒险','大一上 · 第二天 07:36',500,'gate','li@room')
walk('early','room','第一次比她早到教室')
act('clap','room','最后一页幻灯片亮了','使劲鼓掌',fx='clap')
talk('smile','陶安然','后排那位同学，你拍得比我的演讲时间都长。')
talk('alarm','红丸','我那阵子设了六个闹钟。后来我自己也说不清，早八到底在盼什么。','翻到寒假')
scene('01','真心话 / 大冒险','大一寒假 · 23:08',17600,'desk')
thread('winter','''
陶安然 / 成绩出来了！我的展示九十二。你呢？
红丸 / 八十六。老师说我课堂参与度特别高。
陶安然 / 有六分是掌声吧。 / 输入一段话
红丸 · 草稿 / 我好像不是为了上课才起这么早。我喜欢你。 / 发送
陶安然 / 哈哈哈，你们在玩真心话大冒险吗？ / 看看两个选项
''')
step('game','mini','真心话大冒险',who='陶安然',line='你选的是哪个？',a='真心话',b='大冒险')
step('leave','close','关掉小游戏',who='陶安然',line='那他们问了你什么？~行，截图交差吧。',a='关闭小游戏')
phone('honest','红丸 · 草稿','没人让我说。我没在玩游戏。我就是喜欢你。','发送')
phone('no','陶安然','我明白了。谢谢你认真告诉我。对不起，我一直把你当很好的同学。','收起手机')
auto('quiet','silent',2)
phone('win','方阳','赢了吗？','没玩。')
phone('never','红丸','没玩。','锁屏')
auto('ping','buzz',1.4)

def export(path):
    assert all(len(r)==18 for r in rows)
    Path(path).write_text('\n'.join('|'.join(r) for r in rows)+'\n',encoding='utf8')

scene('02','顺手帮个忙','春季学期 · 班委群',1400,'desk','dan@office,qi@court,shu@canteen')
thread('class','''
唐清禾 / 班长，明天有空吗？开学要补的东西有点多。
红丸 / 有。 / 查看附件
唐清禾 / 我在做全班的学籍核对，你能顺路送一下材料吗？ / 先去办公室
''')
walk('firstjob','office','顺路 01 · 去班务办公室')
chat('jobs','''
唐清禾 / 新表格我填好了，麻烦你带给东楼那边。谢谢啊。
红丸 / 嗯。你还要什么？
唐清禾 / 别的我来。去上课吧。 / 拿文件
''')
walk('job2','room','顺路 02 · 把材料送到教室','蓝色文件夹')
act('file','room','按学号排好材料','分发文件','蓝色文件夹','paper')
talk('pencil','文翰','我写个名字的工夫，你把没来的同学的笔都削了。')
talk('reply','红丸','那咋了。')
phone('locate','唐清禾','两份没签名的材料，一份写“左撇子”，另一份写“吃饭用两只手”。你先找谁？','左撇子','用两只手的')
branch('-locate')
walk('southpaw','court','找那个用左手投篮的人','待认领的材料')
talk('missleft','方阳','不是我。我左右手命中率一样，因为都投不进。文翰在吃饭。')
walk('fork1','canteen','去食堂找文翰','待认领的材料')
talk('penleft','文翰','纸给我。我左手拿筷子，右手拿勺，腾不出来。','替他按住纸')
branch('+locate')
walk('twohands','canteen','去食堂等一个两只手都没空的人','待认领的材料')
talk('fork2','文翰','你怎么知道是我的？另外一张也是我的。我昨晚忘了已经填过。')
act('fork3','canteen','把两张表反过来对光看','比对笔迹','待认领的材料','paper')
talk('dupe','红丸','两张表，俩外号，同一个人。牛逼。')
branch()
act('fixed','canteen','把重复的材料撤掉','留一份签名','待认领的材料','handin')
phone('newjob','唐清禾','幸好你看出来了。我在清点名单，正好多出一个人。','这次可真顺路')

scene('02','顺手帮个忙','三月 · 周一午休',5800,'room','dan@library')
phone('boxes','唐清禾','教材到了，我跟人借了辆小车。你要是刚好在图书馆……','马上到')
walk('books','library','顺路 03 · 找到那批教材')
talk('wheels','唐清禾','车轮坏了，我去换一辆。哎，别直接抱啊！')
act('lift','library','把两摞书摞成一摞','抱起纸箱')
walk('load','room','顺路 04 · 把书送回阶梯教室','一整箱教材','heavy')
act('dropbox','room','手可以松开了','放下纸箱','一整箱教材')
talk('lunch','方阳','给你留了饭。菜在饭下面，饭在你刚搬的书下面。','扒拉出来')
phone('yum','唐清禾','谢谢班长，今天你真救了我一命。','存下这条消息','回个小狗表情')
talk('zoomin','红丸','我把那句谢谢看了十七遍。~她也回了只小狗。两只小狗挨着，我截了张图。')
scene('02','顺手帮个忙','四月 · 下午第二节',8100,'gate','dan@office,qi@court,shu@canteen')
phone('that','唐清禾','那个……','去搬箱子')
walk('sprint','library','顺路 05 · 提前去图书馆')
act('rush','library','搬起仅剩的那只箱子','抱紧')
walk('sprint2','office','顺路 06 · 抢在下一条消息之前','一个空箱子','heavy')
chat('empty','''
红丸 / 放这儿行吗？
唐清禾 / ……我想问上次那个空箱子在哪儿。老师说可以扔了。
红丸 / 那我再拿回去。
唐清禾 / 放这儿吧。你先歇会儿。
''')
phone('forms','唐清禾','我去开会。还差两张回执，晚点我去收。','我去吧')
walk('form1','canteen','顺路 07 · 食堂收第一张回执')
talk('noink','文翰','带笔了吗？我刚才拿筷子签的。','递笔')
act('sign1','canteen','补签第一张回执','收下')
walk('form2','court','顺路 08 · 球场收第二张回执','回执 1 / 2')
talk('late','方阳','这个礼拜第三回了，你每次都穿球衣来收表。','等他签完')
walk('form3','office','顺路 09 · 送回两张回执','回执 2 / 2')
talk('unasked','红丸','她也没让我全做。可每次手机一震，我就想，万一这次找我出去玩呢？')
phone('again','唐清禾','班长，下周的场地申请我放桌上了。你今天还顺路吗？','看一眼球场群')
phone('four','文翰','三缺一。我们先给你占着位置，六点关灯。','把材料放回去')
act('decline','office','把手里的材料放回桌上','放回桌上','场地申请表','paper')
phone('nojob','红丸 · 草稿','今天我有事。','发送')
phone('okay','唐清禾','好，那我明天去。上次的饭钱转你了，记得收。','换球鞋')
walk('practice','court','第一次不顺路 · 去打球','篮球')
act('practiceshot','court','站在投球线，试投一次','投篮','篮球','shoot')
auto('practicehit','shot',3.6,'方阳','我就说他会来。')
talk('whoops','文翰','你他妈往哪儿投呢？','去捡球')
auto('route','rewind',2.5,'','球滚过边线。下一次捡到它，已经在海的另一边。')

scene('A','本周已记录 2 小时','赴美后 · 远帆同行计划',2100,'gate','zhou@mentor')
phone('joboffer','周老师','你是中外班班长吧？大三来这边交换，正好带带新同学。想试试 Peer Mentor 吗？','当面了解')
walk('help','mentor','支线 · 去项目办公室')
talk('offer','周老师','具体工作自己记，周五我统一给你报工时。')
talk('yes','红丸','好的老师。','领取工作单')
for i,(day,pt,job,load,detail) in enumerate([
    ('周一','gate','替晚点的新同学接行李','接站名单','航班从下午改到半夜。你举着牌子，认识了三辆机场大巴的司机。'),
    ('周二','hall','把门卡逐一送到宿舍','门卡箱','307 的门卡在 308，308 的人正在帮你找 307。'),
    ('周三','library','帮新生开通借阅权限','登记表','最后一位同学开通后，图书馆准时闭馆。'),
    ('周四','room','给补课的同学再做一遍迎新','迎新讲义','这间教室的投影仪也终于认得你了。'),
    ('周五','canteen','核对餐卡与姓名','餐卡名单','你帮所有人解决了午饭。轮到你，窗口收了。')],1):
    walk('mentor'+str(i),pt,day+' · '+job,load)
    act('work'+str(i),pt,'工作单 0'+str(i)+' · '+job,'完成并登记',load,'paper')
    talk('log'+str(i),'工作记录 · '+day,detail,'翻到下一页')
phone('weekday','工作记录','系统要求上传两个例子证明本周工作。哪一件能找人签字？','周一的航班','周三的借阅卡')
branch('-weekday')
walk('flight','gate','找接站的新同学核对时间','工作记录')
talk('airport','新同学','还好那天你在。你一直把那块牌子举那么低，我差点以为是行李。')
act('flightmark','gate','把航班抵达时间添进工作单','记录抵达时间','工作记录','paper')
branch('+weekday')
walk('borrow','library','找图书馆值班员补记录','工作记录')
talk('checkout','值班员','登记簿上写着你带了十个人。底下还有一笔你借的《如何拒绝别人》。')
act('bookmark','library','在借阅卡复印件上签字','附上复印件','工作记录','paper')
branch()
walk('clockin','hall','第二份凭证 · 门卡签收簿','工作记录')
act('clockstamp','hall','拍下那张被划了六次的签收簿','上传图片','工作记录','snap')
phone('printer','工时系统','附件已保存。建议使用更短的文件名。','改为「忙」')

walk('report','mentor','提交这一周的工作单','五天的工作记录')
act('total','mentor','对照工作单，打开工时系统','核对本周','五天的工作记录')
auto('hours','buzz',3.5,'远帆同行计划','本周已记录 2 小时。','工时已提交')
thread('why','''
红丸 / 老师，周一接站和后面这几天都算在里面吗？
周老师 / 本周就按两小时报。下周还要辛苦你。
红丸 · 草稿 / 好的老师。 / 发送
''')
walk('curse','dorm','回寝室再开口')
chat('private','''
红丸 / ……傻逼。
方阳 / 有人跟我说她私下还骂过咱们中国学生。我没亲耳听到。
文翰 / 下周接机几点？你把单子给我，我陪你去。
红丸 / 牛逼。 / 放下工作单
''')

def party(k, target, lines, draft):
    scene(k[:2],chapters[k[:2]],target+' · 公共休息室',17400,'hall','shu@-21.5:-16.5:0,qi@-19.5:-16.5:0,mo@-17.5:-16.5:0')
    walk(k+'sit','table','到休息室，找到自己的座位',fx='reset')
    if k=='03a': talk('visit','方阳','你看，子睿又来串门了。他上回借的碗都还没还。','给他挪个位子')
    for j,(who,line) in enumerate(zip(['文翰','方阳','子睿'],lines),1):
        talk(k+'lamp'+str(j),who,line,'看向下一根拉杆' if j!=3 else '看向发送键','lamp'+str(j))
    act(k+'push','table','三根拉杆亮了 · '+draft,'按下发送键',fx='push')
    auto(k+'sent','sent',2,'红丸',draft,'已发送')

scene('03','她那边天都亮了','美国 · 第一个没课的周末',13300,'dorm')
phone('oldfriend','小柚','你高中毕业那天是不是还欠我一张照片？','哪个？')
walk('search','desk','在书桌边翻高中相册')
scene('03','她那边天都亮了','相册回忆 · 高中毕业前一天',9600,'gate','mei@room')
walk('album','room','回忆里 · 取走毕业照底片')
talk('campusmei','小柚','等下帮我拍一张空教室吧。毕业照人人有，我想记住没人的时候。')
act('emptyroom','room','找个能看见最后一排的角度','按下快门',fx='snap')
talk('deskphoto','小柚','放大点。你桌上那个“早”还在。')
talk('mark','红丸','那个是“草”。我写到一半老师来了。')
walk('photo2','court','跟小柚去拍最后一张合照','毕业照底片','classmate')
act('cap','court','听见倒数，抛出学士帽','抛帽子',fx='cap')
auto('freeze','snap',3.2,'小柚','三、二……你倒是松手啊！')
scene('03','她那边天都亮了','美国 · 第一个没课的周末',13300,'desk','qi@window')

thread('year','''
小柚 / 操场那张。别人都在抛帽子，你在跳起来抢篮板。
红丸 / 我那是怕砸着人。 / 找到了，发过去 / 先给自己打码
小柚 / 你后面那个看台我每次跑八百都想翻过去。~你把自己脸挡了有什么用？旁边还有人跳那么矮吗？
红丸 / 哈哈哈哈哈哈哈哈哈
小柚 / 我到现在还记得你给我配速。第一圈你就跟丢了。
''')
walk('bedtime','bed','拿着手机回到床边',fx='night1')
act('sleep1','bed','试着睡一会儿','躺下',fx='sleep')
auto('blocked','buzz',2.8,'系统','你现在不能休息，附近有一条新消息。')
thread('night','''
小柚 / 你那边能看见月亮吗？我这边下雨了。
红丸 / 我去窗边看看。 / 帮她看看
''')
walk('moon','window','去北窗，找一块没起雾的玻璃',fx='night2')
act('photo','window','给她拍窗外那轮月亮','拍照',fx='snap')
thread('replymoon','''
小柚 / 你这像拿煤球拍了个路灯。
红丸 / 原图要加载一下。
小柚 / 加载好了。是个高清的路灯。
红丸 / 你今天怎么不去画室？
小柚 / 在等面试电话。你跟我说点没用的吧，让我分分神。
''')
walk('pacing','hall','边走边聊，别吵醒室友',fx='night3')
phone('joke','红丸 · 草稿','高中后门那家炒粉的老板还给我点赞。','讲炒粉的事','讲跑八百的事')
phone('laugh','小柚','他给你点赞是因为你赊了两碗。~我后来一直等你追上来。你在后面给自己喊加油呢。','继续聊')
walk('round','toilet','走廊到头了 · 再走两步',fx='night4')
phone('school','小柚','电话来了！等我一下。','回寝室等')
walk('bedtime2','bed','再试一次，应该能睡了',fx='night5')
act('sleep2','bed','把手机放到枕头下','闭眼',fx='sleep')
auto('blocked2','buzz',2.8,'系统','你现在不能休息，附近有一条新消息。')
thread('dawn','''
小柚 / 过了！刚挂电话我妈就冲进来了！
红丸 / 牛逼！我都替你紧张。
小柚 / 谢谢你陪我等。你那边都几点了？快睡！
''')
walk('morning','window','拉开窗帘',fx='night6')
talk('dawn1a','方阳','又一宿？她那边天都亮了，你这边也快了。')
talk('bet','红丸','她这要是不喜欢我，我把这床吃了。')
party('03a','几个通宵之后 · 散席前',['一宿一宿地聊，换你你跟我聊吗？信我。','她面试过了第一个跟谁说的？信我。','信我。迟早得说。你要是不说，我就不关灯。'],'小柚，我喜欢你。要不要在一起？')
phone('cold','小柚','哈哈哈哈哈，你来真的啊？你不会以为我熬了两天夜就是爱上你了吧？','扣下手机')
auto('fridge','fridge',5,'','','')
talk('hand','文翰','……水给你放这了。','回房间')
walk('food','bed','回自己的床边')
act('eat','bed','把准星移到枕头上，再挪开','移开视线',fx='eat')
auto('shut','silent',2.4)

scene('B','红色预警','纽约旅行 · 第五街',6300,'gate','kai@shop')
phone('perfume','阿凯','我没带够钱。能不能先帮忙垫点礼物的钱？回去就给你。','去找他')
walk('luxury','shop','支线 · 去第五街商店')
talk('smell','阿凯','这瓶香水。还有旁边玻璃柜里那件。')
talk('cost','红丸','这他妈好几百美元啊。')
talk('later','阿凯','我知道，回去就转。','接过购物袋')
act('pay','shop','先垫付这笔购物款','刷卡并留小票',fx='buzz')
phone('slip','电子小票','礼品和香水开在同一张小票上。收据打算怎么留？','多印一份','用手机拍照')
branch('-slip')
act('slipa','shop','请店员补打一份收据','重新打印','购物小票','paper')
talk('fold','店员','两张纸，一笔钱。别把它们加起来。')
branch('+slip')
act('slipb','shop','把订单号和日期都拍进来','拍下购物小票','购物小票','snap')
talk('pocket','红丸','我把照片发到了只有我一个人的群里。群名叫“这次一定记住”。')
branch()

walk('receipts','gate','去集合点，等转账通知','购物小票')
thread('owed','''
红丸 / 到了没？小票我拍给你？
阿凯 / 回头弄。
红丸 / 第一次回头是周四。今天周一了。 / 再查一次账单
''')
scene('B','红色预警','返校后 · 项目办公室',3500,'gate','zhou@mentor')
walk('claim','mentor','带着购物凭据去办公室','纽约购物小票')
act('present','mentor','把小票上的项目逐项圈出来','出示小票','纽约购物小票','paper')
talk('call','周老师','是上次一起出去买的东西？好，我来联系他。')
phone('refund','账户通知','纽约购物垫款已到账。','核对小票')
phone('thanks','红丸 · 草稿','谢谢老师。','亲手发送')
talk('contradiction','红丸','我上次在寝室骂谁来着？')
scene('B','红色预警','另一个寒假 · 宿舍',17500,'bed','shu@window,qi@bed')
phone('alert','银行卡提醒','有一笔新消费。','查看详情')
walk('bank','desk','去书桌找自己的卡')
act('compare','desk','卡还在，核对交易记录','展开交易详情')
phone('bad','红丸','这笔我没刷啊。我的卡一直在我这儿！','喊醒室友')
auto('red','panic',7,'红丸','抽象！抽象！我卡怎么自己出门了？','走廊监控 · 02:44')
chat('advice','''
红丸 / 我怀疑是阿凯。上回纽约……
文翰 / 上回归上回。这笔谁刷的还不知道。你先跟银行确认。
方阳 / 我来找电话。你先坐下。你现在圆得根本站不住。
''')
act('bankend','desk','分开保存两件事的记录','把小票收好','纽约购物小票','paper')

scene('04','牵手，一种主观运动','国内 · 下一届的迎新周',2600,'gate','yun@office')
phone('nextclass','青棠','学长好，我是下一届中外班班长青棠。能借一下你们的班会记录吗？','去找旧档案')
walk('archive','office','在办公室见新任班长')
chat('passdown','''
青棠 / 你这份表里有两个第十七号。
红丸 / 上面那个是他的学号，下面那个是他欠我们的班费。
青棠 / 怪不得合计数是个电话号码。 / 拿上旧账本
''')
walk('oldbill','library','把旧账本带去图书馆核对','旧账本')
act('sort','library','把班费和学号拆成两列','重新编号','旧账本')
thread('forward','''
青棠 / 收到！我再做一版给后面的班长留着。
红丸 / 有问题随时找我。我睡得晚。
青棠 / 学长，我把表头锁了。这样你下次填不坏。
''')
scene('04','牵手，一种主观运动','两届班长 · 期末交接',11100,'library','yun@room')
phone('audit','青棠','教室钥匙少了一把。你上次还到哪儿了？','班务办公室','球场旁边')
branch('-audit')
walk('roomkeys','office','先找挂钥匙的小钩子')
act('lookkeys','office','摘下贴着「101」的牌子','翻到背面')
talk('smallprint','红丸','背面写的“101 号储物柜”。我们教室的钥匙是放球袋里了。')
walk('roomkeys2','court','找回自己的球袋')
branch('+audit')
walk('ballbag','court','找回自己的球袋')
act('bags','court','把外袋里的东西都倒出来','翻找')
talk('things','红丸','两条鞋带。一个乒乓球。半张电影票。为什么还有一把勺子？')
branch()
act('keyring','court','从球袋夹层摸到一串钥匙','取出钥匙')
walk('keystoyun','room','把钥匙交接给青棠','教室钥匙')
talk('copykey','青棠','这条红绳给你。以后丢了，顺着绳找。')
talk('remember','红丸','后来我从美国回来，才发现球袋上还挂着那条红绳。')

scene('04','牵手，一种主观运动','赴美后 · 寒假回国',10300,'gate','yun@canteen')
walk('meet','canteen','去食堂门口等青棠')
talk('back','青棠','你前天还在美国，今天就来这儿吃粉？','一起出去逛逛')
walk('outwalk','park','和青棠走到樱花街','两杯热饮','pair')
auto('cross','cross',4.2,'','','樱花街 · 路口')
talk('bye','青棠','我从这边坐车。开学见啊。')
scene('04','牵手，一种主观运动','回到美国 · 寝室夜谈',18300,'dorm','shu@bed,qi@window')
chat('version','''
红丸 / 她牵我手了。
方阳 / 谁？
红丸 / 青棠啊！
文翰 / 牵了多久？
红丸 / 这东西看体感。
方阳 / 来。站好。再给我们演一遍。 / 进入回放
''')
scene('04','牵手，一种主观运动','同一路口 · 回放台',11500,'park')
act('lever1','park','切到「红丸口述」','拉下回放拉杆',fx='lever')
auto('glory','dream',9,'红丸','当时，整条街的人都在祝福我们。','红丸口述 · 0.4 倍速')
act('lever2','park','现在切到「现场回放」','扳回拉杆',fx='lever')
auto('real','real',3.8,'','','现场回放 · 原速')
chat('verdict','''
方阳 / 停。哪儿呢？
红丸 / 就矿车响那一下。
文翰 / 这俩手碰一下，矿车都没来得及出画。
红丸 / 那咋了。
''')
party('04a','寒假之后 · 又一轮',['杯子放这。信我，我刚才真看见手了。','学长，班长，多配。信我，再来一杯。','信我。你倒是问问人家自己怎么想的。'],'青棠，我喜欢你。可以和我在一起吗？')
thread('remain','''
青棠 / 谢谢你跟我说。可是学长，我对你没有那种感觉。
青棠 / 以后还能像以前那样做朋友吗？
红丸 · 草稿 / 能。 / 发送
''')
talk('miss','红丸','我打“能”的时候挺快的。后来，隔几天还是会翻那段聊天。')
scene('04','牵手，一种主观运动','又过了一阵 · 返校路上',10800,'gate','shu@park')
phone('army','青棠','我去当兵啦。手机不一定能随时看，替我跟大家问好！','一路顺利')
walk('tell','park','把消息带给文翰')
talk('army2','文翰','你俩这要是成了，照你那个说法，下一章得叫“军婚”了。')
talk('army3','红丸','你也知道得加个“要是”。')
talk('count','文翰','那初月呢？你跟我说第一次见她就……')
auto('backwards','rewind',3.8,'','','往前翻 · 刚到美国的第一个星期')

scene('05','毕业的时候再说','刚到美国 · 第一个星期',3600,'park','shu@3.1:6:60')
auto('pass','pass',5,'初月','借过，谢谢。','新生报到日')
chat('initial','''
红丸 / 我好像爱上她了。
文翰 / 她刚干吗了？
红丸 / 她刚从那儿过去了。
文翰 / 那我刚才也过去了。
红丸 / 你过去就过去了。
''')
scene('05','毕业的时候再说','抵美第八天 · 报到处',5000,'gate','qiu@mentor')
walk('signup','mentor','把报到表放回项目办公室','报到表')
talk('welcome','初月','你也是一起交换过来的吧？帮我扶一下门行吗？','把门扶住')
act('door','mentor','等她把画板搬过去','松开手')
talk('poster','初月','谢谢！我们在做周末市集的海报。想来的话群里报名就行。')
phone('sign','方阳','你报名画海报了？你会画什么？','画圆','画篮板')
phone('skills','红丸','画圆。实在不行我自己站纸上。~画篮板。方的。我熟。','看群里的照片')
scene('05','毕业的时候再说','抵美第九天 · 海报小组',7600,'mentor','qiu@library')
talk('pickup','海报小组','借张大纸先打个草稿。取材不限，就画你最熟悉的东西。','领一张纸')
branch('-sign')
walk('circle','canteen','画圆 · 去食堂借一只盘子')
act('plate','canteen','选最大的那个盘子','沿着盘边描一圈','海报底稿','paper')
talk('oil','红丸','形状挺圆。味道是鱼香肉丝。')
walk('trace','library','把底稿送到图书馆','一张有味道的圆','')
branch('+sign')
walk('rect','court','画篮板 · 去球场抄轮廓')
act('draw','court','对照篮板的比例','把线画直','海报底稿','paper')
talk('board','红丸','头一次站这么久都没打铁。')
walk('draw2','library','把底稿送到图书馆','手绘篮板')
branch()
talk('keepart','初月','这个圆留着。我把它改成市集的太阳。~这个框留着。我把它改成市集的入口。')
talk('orderart','初月','大标题还没想好。你觉得哪个看起来热闹？')
phone('posterpick','海报小组','周末的市集缺一个标题。','欢迎光临','路过也算来过')
talk('stamp','初月','好，就用你的。明天下午我去贴。','帮忙压住纸角')
act('press','library','按住纸角，等胶水干透','松手','海报底稿')

scene('05','毕业的时候再说','抵美第十二天 · 市集',10100,'mentor','qiu@shop')
walk('market','shop','去看做好的市集海报')
act('pin','shop','给海报的最后一角按上图钉','按好')
talk('headline','市集海报','欢迎光临。太阳旁边有一颗小小的篮球。~路过也算来过。底下印着所有参与者的名字。')

talk('artist','初月','好了。这周终于可以睡个懒觉了。')
party('05a','抵美约两周 · 聚餐',['我从来没见过你这么喜欢一个人。信我。','两周够了，我爸妈相亲才吃了一顿饭。信我。','信我。她问你会不会画画，你倒是说说心里话。'],'初月，从第一眼起我就喜欢你。')
thread('noagain','''
初月 / 谢谢。但我不喜欢你，我们就当普通朋友吧。
红丸 / 哈哈哈哈哈哈哈哈哈，好。 / 收起手机
''')
talk('mouth','文翰','你刚才一个字都没笑出来。')
scene('05','毕业的时候再说','后来 · 又一个学期',8900,'court','shu@court')
talk('secret','红丸','后来整个学期，我都没再跟她提过这个事。')
talk('secret2','文翰','嗯。你都跟我提。')
talk('plan','红丸','等毕业的时候吧。送件礼物，把心意说清楚。','去挑一件礼物')
walk('present1','shop','去店里看看毕业礼物')
phone('choose','购物清单','一册空白速写本。一套木头印章。','挑速写本','挑木头印章')
act('wrap','shop','把选好的礼物包好','系上纸绳',fx='paper')
branch('-choose')
walk('sketch','library','去图书馆给速写本配张书签','毕业礼物')
act('artmark','library','把海报缩印成一张书签','夹进最后一页','毕业礼物','paper')
branch('+choose')
walk('stampwalk','mentor','去项目办公室借个印台','毕业礼物')
act('stampmark','mentor','在草稿纸上试盖小月亮','按下印章','毕业礼物','paper')
branch()

walk('present2','desk','把礼物带回宿舍书桌','毕业礼物')
act('boxit','desk','放进桌上的红盒子','装箱','毕业礼物','packing')
talk('which','红丸','第一页我一笔都没动，留给她自己画。~我试了一下那枚小月亮。盖反了。','拿一张便签')
act('sticker','desk','在盒盖上写「毕业再说」','贴上便签',fx='paper')
auto('years','silent',3.2,'','','日历翻回了开场那一页')
scene('05','毕业的时候再说','美国 · 交换生宿舍 02:17',18000,'dorm','mo@window,qi@bed')
talk('five','方阳','我刚跟文翰打赌，说你到现在谈过五次恋爱。')
talk('five2','红丸','放屁。我从来没说过我谈了五次恋爱。')
talk('five3','红丸','我说的是，我有五段感情史。')
talk('five4','方阳','行。那我欠他一碗粉。')

talk('now','子睿','你等毕业干什么？万一她后来改主意了呢。')
talk('now2','红丸','不是说好了，毕业再说吗？')
talk('now3','子睿','就发一句。信我，这把稳了。','拿起手机','deskpower')
phone('repeat','寝室群 · 文翰','谁离红丸近？快把他手机收了，他又要表白了！','划走这条通知')
phone('reveal','收件人 · 初月','上次的聊天停在“我们就当普通朋友吧”。','查看未发出的消息')
phone('second','红丸 · 草稿','初月，我还是喜欢你。我想再问你一次，你的答案还是一样吗？','按下发送键')
auto('sentagain','buzz',3.5,'','对方正在输入……')
thread('boundary','''
初月 / 红丸，我上次已经说清楚了。答案没有变。
初月 / 我把你当朋友，才愿意继续跟你说话。请别再问了。
初月 / 如果这件事还要一直谈下去，我真的没法跟你继续做朋友。 / 放下手机
''')
walk('giftcheck','desk','去看看书桌上的盒子')
act('keep','desk','便签还粘着，礼物留在原处','合上盒盖')
auto('pause','silent',4)

scene('06','把红丸带出去走走','同一间宿舍 · 02:24',18400,'desk','shu@-22.8:-30:160')
act('discover','desk','低头，找到藏在书桌下的线路','掀开挡板',fx='deskpower')
act('cut','under','按住 Shift 钻到桌下，拆掉红石','挖掉中间的红石',fx='cut')
auto('click','click',4.2,'','','')
talk('balltime','文翰','……打球去？','拿上篮球')
step('outside','walk','把红丸带出去走走','court',fx='out',item='篮球')
scene('06','把红丸带出去走走','露天球场 · 夜风',18800,'court','shu@30:17:48')
act('firstball','court','站在投球线，对准篮筐','投出第一球','篮球','shoot')
auto('clang','shot',4.2)
act('take','court','接过他递来的球','伸手接球',fx='catch')
talk('touched','文翰','卧槽，红丸牵我手了！')
talk('correct','红丸','碰了一下。你他妈别乱传。')
auto('beat','silent',0.65)
auto('both','laugh',2.8,'两个人','哈哈哈哈哈哈哈哈哈！')
act('lastball','court','再投一次','投出第二球','篮球','shoot')
auto('air','release',0.72)
step('credits','credits',fx='credits',seconds=24)
step('done','done','自由漫步 · 按 4 至 8 翻看纪念物')
