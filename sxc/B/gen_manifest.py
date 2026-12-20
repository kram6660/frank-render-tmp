# gen_manifest.py — 由 rel/<key>/light.json + sxc_spec.py + Atmo.tsx(SCENE_ATMO) + D/asset_needs.json 生成 scenes_manifest.json 与 light.json
import json, re, os, sys
B = '/workspace/work/sxc/B'; os.chdir(B)
run_ids = dict(a.split('=') for a in sys.argv[1:])
exec(open('sxc_spec.py', encoding='utf-8').read())
need = json.load(open('/workspace/work/sxc/D/asset_needs.json'))
atmo_src = open('Atmo.tsx', encoding='utf-8').read(); atmo_src = atmo_src[atmo_src.index('export const SCENE_ATMO'):]
ATMO = {}
for m in re.finditer(r"^  (\w+): \[(.*)\],$", atmo_src, re.M):
    ATMO[m.group(1)] = [dict(kind=k, part=p) for k, p in re.findall(r"kind: '(\w+)'.*?part: '(\w+)'", m.group(2))]
BUILDER = dict(zhangjia='sc_zhangyard', caravan='sc_mtnroad', firenight='sc_zombiefire', farewell='sc_pavilion10', digou='sc_gully', forge='sc_refinery')
REV = dict(shangcity='r2', banquet='r2', lordhall='r2', maze='r2', bridal='r2')
NOTE = {
 'zhangjia': '高墙夹逼的灰院：正屋+偏房+井+水缸+柴垛+晾衣+枯树；前景屋檐角/扫帚水桶。雨+雾+落叶。',
 'hut': '低矮柴房：木板墙漏光缝、破窗光柱、土炕补丁被、旧桌油灯；前景柴堆+破帘。',
 'caravan': '晴天山路：蜿蜒土路上三辆货车+「商」旗、松林、远山；前景松枝/石/野花。',
 'caravancamp': '傍晚车阵：货车围圈、三顶帐篷、中央篝火、「商」旗；前景车轮/木箱。烟+火星+篝火暖晕。',
 'beastplain': '昏黄逆光荒原：尘墙前兽群剪影奔来、龟裂地、兽骨、翻倒货车；前景角骷髅/枯树。',
 'firenight': '夜火海：黑松林剪影前火墙+僵尸剪影、翻倒燃烧货车、燃烧枯树、冷绿月；前景燃烧木箱/车轮。',
 'shangcity': '山头俯瞰：护城河、长城墙+城门楼、城内殿宇+七层塔、城头「商」旗。',
 'banquet': '朱漆宴厅：两列宴案、红灯笼、金屏风、「商」匾、主座台、红毯；前景柱+纱幔/酒樽果盘。',
 'auction': '暗紫拍卖厅：两层包厢、圆台玉座光罩+顶聚光、弧形席位、「拍/卖」幡；前景椅背+帘/举牌「叁」。',
 'lordhall': '纵深大殿：金柱两列、左高窗斜光、两侧席位、宝座台阶、金山屏风、「商」巨匾、铜鼎。长辈召见/内乱同用（可调色）。',
 'farewell': '黄昏长亭：长方长亭「十里亭」匾、「十里」碑、垂柳×3、古道远去、远城剪影；前景垂柳丝。柳絮+落叶。',
 'boudoir': '深夜闺房：圆月窗竹影、帐幔床、书案烛台铜镜、墙上通缉令画像（墨线人像）、屏风；前景烛台+纱帐。',
 'digou': '南疆深谷：两侧赭红层理峭壁、一线天亮云+光束、溪、蕨与垂藤；前景岩+藤。',
 'cloud': '云端：脚下云台、远方云海与破云群峰、天边上极天鹰剪影；前景云团。',
 'maze': '梦境胎土迷宫：粉陶圆顶墙回环、拱门、地面金色莲花曼陀罗（佛光莲纹）、金色光花、浮空土岛、远处光茧。',
 'bridal': '洞房：深红内室、窗上双喜（两「喜」并排代 囍）、大红帐婚床、案上一对红烛（带喜字）合卺杯、彩绸；前景红帘。',
 'demonmanor': '魔头府：黑石大殿、血月圆窗、骷髅宝座、「魔」字血旗、火盆、尖刺柱+铁链；前景火盆/刺柱。',
 'forge': '炼道工坊：后部巨型青铜炼炉（炉口火光）、材料架罐、铁砧、冒泡丹鼎、工作台发光材料、地面符纹环、悬链；前景链钩/罐架。',
 'tribulation': '渡劫：头顶漩涡雷云+雷眼、四道落雷、群峰剪影、孤峰石台（符环）；前景岩+焦树+小雷。',
}
sc = {}; light = {}
for k, sp in SPEC.items():
    L = json.load(open(f'rel/{k}/light.json'))
    lj = dict(name=L['name'], char_light=L['char_light'], light_txt=L['light_txt'], key=L['key'], rim=L['rim'], amb=L['amb'], fog=L['fog'], line=L['line'],
              rim_rule='rim 只在人物轮廓内 source-atop，强度 ≤0.35')
    light[k] = lj
    dspec = need['scenes'].get(k, {}).get('spec', {})
    sc[k] = dict(name=L['name'], asset=f'scenes_{k}.tar', rev=REV.get(k, 'r1'),
                 tar_layout=f'{k}/far.jpg, {k}/mid.png(透明), {k}/fg.png(透明), {k}/light.json, {k}/comp.jpg',
                 far=f'scenes/{k}/far.jpg', mid=f'scenes/{k}/mid.png', fg=f'scenes/{k}/fg.png',
                 res=L['res'], cam=dict(loc=[round(x, 2) for x in L['cam']['loc']], lens=L['cam']['lens']),
                 parallax=dict(far=0.15, mid=0.45, fg=1.25, fg_blur_px=6, fg_scale=1.06), light=lj, atmo=ATMO.get(k, []),
                 content=NOTE.get(k, ''), builder=BUILDER.get(k, 'sc_' + k),
                 D_spec_char_light=dspec.get('char_light'), D_shots=need['scenes'].get(k, {}).get('shots', []),
                 stage='人物站位：mid 层画面中下部中央留空；Blender 世界坐标 y≈0、|x|≤3（相机在 -Y 看 +Y，同星宿 v2 约定）')
PROPF = sorted(f[5:-4] for f in os.listdir('rel/props'))
props_map = {}
for p in need['props']:
    if p.startswith('fx:'): continue
    props_map[p] = dict(png=f'props/prop_{p}.png' if p in PROPF else None, also_in_scene=None)
props_map['burning_carts']['also_in_scene'] = 'firenight/caravancamp（燃烧货车已在 firenight 景内）'
props_map['beast_silhouettes']['also_in_scene'] = 'beastplain（远景兽群已烘进 far/mid）'
props_map['furnace']['also_in_scene'] = 'forge（炼炉在 far 层）'
props_map['wanted_poster']['also_in_scene'] = 'boudoir（墙上已挂一张小的）'
props_map['flames']['also_in_scene'] = 'firenight'
extra = [p for p in PROPF if p not in props_map]
man = {
 '_doc': '商心慈篇 sxc 场景路产物清单（B 路）。release kram6660/frank-render-tmp tag sxc；每景一 tar；道具 scenes_props.tar。画风同星宿 v2 B：Blender 4.2.5 程序化建模 + Cycles 纯自发光 N·L 二/三阶色带 + Freestyle 描边，远景距离雾。scene key = D/asset_needs.json 的 key（无需改名）。',
 'release': dict(repo='kram6660/frank-render-tmp', tag='sxc', workflow='.github/workflows/sxc-scenes.yml', **run_ids),
 'source': dict(blender='sxc/B/sxc_scene.py + sxc_spec.py + sxc_scene_sets.py + sxc_scene_props.py（repo 同路径；沙箱 /workspace/work/sxc/B/，sets 由 sets_helpers/sets_new_helpers/sets_scenes_a|b|c.py 拼成）',
                remotion=['sxc/B/Atmo.tsx（天气/粒子层，确定性；新增 catkins/candle/bolts/incense/steam/beam）', 'sxc/B/SceneLayers.tsx（三层视差+天气层组件，同星宿 v2）'],
                review='sxc/B/make_review.py（天气层用 atmo_preview/ 离线渲 globalFrame=150）', font='MaShanZheng-Regular.ttf（OFL，repo 内）'),
 'determinism': '同星宿 v2：粒子位置 = globalFrame/fps 解析式，逐帧抖动 = rng(globalFrame, layerId, i)；必须传 globalFrame。bolts 只画闪电线 + 顶部 ≤0.22 柔光，不做全屏闪白（flash 规则）。',
 'scenes': sc,
 'scenes_v2_key_map': {'_doc': 'D 路 scenes_sxc.json / asset_needs.json 的 key → B 资产 key（全部同名）；builder = sxc_scene_sets.py 里的函数名；brief = BRIEF 场景清单原名',
                       **{k: dict(asset_key=k, builder=BUILDER.get(k, 'sc_' + k)) for k in SPEC},
                       'brief': {'张家宅院（压抑）': 'zhangjia', '商队山路/荒野（白天）': 'caravan', '兽潮荒原': 'beastplain', '夜间僵尸围攻火海': 'firenight', '商家城远景': 'shangcity',
                                 '商家家宴大厅': 'banquet', '拍卖会场': 'auction', '少主/族长大殿': 'lordhall', '城外十里长亭（送别）': 'farewell', '深夜闺房（烛光+通缉令画像）': 'boudoir',
                                 '南疆地沟+云端': 'digou + cloud', '胎土迷宫（梦境，粉金雾）': 'maze', '洞房（梦境一世）': 'bridal', '魔头府（梦境二世）': 'demonmanor',
                                 '炼道工坊（风天语）': 'forge', '渡劫雷云天空': 'tribulation', '(D 补) 母女陋室': 'hut', '(D 补) 商队营地': 'caravancamp'}},
 'props': dict(asset='scenes_props.tar', layout='props/prop_<key>.png（透明底；方形 1400²，宽幅 2400×1200：beast_silhouettes/crowd_silhouettes/nine_dragon_coffin/shangji_eagle）',
               count=len(PROPF), D_props=props_map, extra_beyond_D=extra,
               note='fx:* 为代码特效，B 未出；道具光为人物同款左前上 (-0.45,-0.75,0.55)，入景按 light.json 调色'),
 'rules': ['同背景 ≤2 连（check_shots）', '每景实体不同（不再一图调色多用；lordhall 兼作长辈召见/内乱，靠机位/调色区分）', 'rim 只在轮廓内 ≤0.35'],
}
json.dump(man, open('scenes_manifest.json', 'w'), ensure_ascii=False, indent=1)
json.dump(light, open('light.json', 'w'), ensure_ascii=False, indent=1)
print(len(sc), 'scenes', len(PROPF), 'props', 'extra', extra, 'missing', [p for p, v in props_map.items() if not v['png']])
