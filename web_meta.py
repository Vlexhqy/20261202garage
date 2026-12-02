# Layer / label / description for every exported object. Executed by export_web.py (lib.py already loaded).
import re

ZP = zf(PORTAL_Y)


def footprint_roof(x, y):
    """True if (x, y) lies over the covered ramp or the garage."""
    return (abs(x) < W2 + 0.3 and PORTAL_Y + 0.4 <= y <= GARAGE_Y) or (abs(x) < 9.9 and GARAGE_Y <= y <= 80.3)


CAR_COLOR = {"M_CarBlack": "黑色", "M_CarWhite": "白色", "M_CarSilver": "银色"}
ICONS = {0: ("限高标志", "限高 2.2 m，超高车辆禁止驶入"), 1: ("限速标志", "限速 5 km/h"),
         2: ("停车场标志", "P：停车场"), 3: ("限重标志", "限重 15 t"), 4: ("楼层标志", "B1：地下一层")}

# (regex on object name, layer, label, info)
RULES = [
    (r"^Floor_Approach$", "ramp", "坡道入口平段", "标高 ±0.00 m\n面层：水泥地坪"),
    (r"^Floor_Ramp_Open$", "ramp", "室外坡道",
     f"长 24.0 m，净宽 6.6 m\n坡度：起坡 4 m 缓坡段，主坡 13%\n标高 ±0.00 → {ZP:.2f} m\n面层：水泥地坪，上段有磨损的绿色防滑漆"),
    (r"^Floor_Ramp_Covered$", "tunnel", "洞内坡道地面",
     f"长 14.2 m（含车库入口段）\n坡度 13% → 0（末端 4 m 缓坡段）\n标高 {ZP:.2f} → {ZG:.2f} m\n面层：水泥地坪，褪色黄色中线"),
    (r"^Drain_Portal$", "ramp", "洞口截水沟", "宽 300 mm，镀锌钢格栅\n拦截坡道雨水，防止流入车库"),
    (r"^Drain_Garage$", "garage", "车库入口截水沟", "宽 300 mm，镀锌钢格栅"),
    (r"^Line_Center_", "markings", "坡道中心线", "黄色虚线（已褪色），线宽 120 mm"),
    (r"^Wall_Ramp_", "ramp", "挡土墙（石材饰面）",
     "长 24.7 m，厚 300 mm\n墙顶标高 +1.00 m，墙高随坡道由 1.0 m 增至约 3.9 m\n饰面：米灰色石材板 900×600 mm，通缝铺贴"),
    (r"^Coping_", "ramp", "挡土墙压顶石", "宽 380 mm，厚 70 mm"),
    (r"^Portal_Lintel$", "portal", "洞口钢梁", f"深灰色钢梁，高 200 mm\n梁底标高 {ZP + CLEAR_H:.2f} m，洞口净高 {CLEAR_H:.1f} m"),
    (r"^Portal_SignBand$", "portal", "洞口标识带", "灰绿色金属板，高 480 mm\n安装限高、限速、P、限重、B1 等标志及“地下车库”字样"),
    (r"^Portal_Stone$", "portal", "洞口上部石材饰面", "与挡土墙同材质"),
    (r"^Portal_Coping$", "portal", "洞口压顶", "顶标高 +1.07 m"),
    (r"^Portal_Text$", "signs", "“地下车库”指示字", "白色字，字高 300 mm"),
    (r"^Portal_Orange", "signs", "“地下停车场”指示牌", "橙色铝板 1000×340 mm"),
    (r"^Wall_Tunnel_", "tunnel", "洞内侧墙", "白色涂料墙面，厚 300 mm"),
    (r"^Tunnel_Ceiling$", "roof", "洞内顶板", f"板底随坡道倾斜，净高 {CLEAR_H:.1f} m\n板厚 300 mm，白色涂料"),
    (r"^Tunnel_Tube_", "lights", "洞内 LED 灯管", "T8 LED 灯管 1.2 m，间距 3 m"),
    (r"^Tunnel_Pipe_Gray$", "services", "洞内给水/消防管", "DN150 镀锌钢管"),
    (r"^Tunnel_Conduit$", "services", "洞内电缆保护管", "DN70"),
    (r"^Island$", "barrier", "收费岛", "长 2.6 m，宽 1.0 m，高 0.18 m\n侧面黄黑警示漆"),
    (r"^Card_Machine$", "barrier", "车牌识别 / 刷卡一体机", "高 1.25 m，面向车道"),
    (r"^Gate_Cabinet$", "barrier", "道闸", "道闸机箱（黄黑警示）+ 直杆 4.3 m，杆高 0.9 m"),
    (r"^SpeedBump$", "barrier", "减速带", "橡胶减速带，黄黑相间\n高 50 mm，宽 350 mm，长 6.6 m"),
    (r"^Garage_Floor", "garage", "车库地坪", f"绿色环氧地坪，局部磨损\n标高 {ZG:.2f} m"),
    (r"^Garage_Ceiling$", "roof", "车库顶板", f"板底标高 {GARAGE_CEIL:.2f} m\n层高 3.0 m，梁下净高 2.45 m，板厚 300 mm"),
    (r"^Garage_Wall_", "garage", "车库外墙", "白色涂料墙面，厚 300 mm"),
    (r"^Garage_EntryBeam$", "garage", "车库入口挡墙梁", f"梁底标高 {ZG + CLEAR_H:.2f} m（入口净高 {CLEAR_H:.1f} m）"),
    (r"^Garage_Sign$", "signs", "“B1 停车场”指示牌", "蓝底白字 2000×300 mm，悬挂于入口梁下"),
    (r"^Beam_X_", "beams", "框架梁（横向）", "400×550 mm，沿柱网横向布置"),
    (r"^Beam_Y_", "beams", "框架梁（纵向）", "400×550 mm，沿车道两侧柱列布置"),
    (r"^Column_", "garage", "车库柱", "600×600 mm，柱网 8.4 m\n四角黄黑防撞护角，高 1.6 m"),
    (r"^Garage_Tube_", "lights", "车库 LED 灯管", "T8 LED 灯管 1.2 m\n车道上方间距 4 m，车位上方间距 5 m"),
    (r"^Sprinkler_", "services", "消防喷淋主管", "DN100，红色涂装"),
    (r"^Duct$", "services", "排风管", "650×350 mm 镀锌风管"),
    (r"^G_Center_", "markings", "车道中心虚线", "黄色虚线 1.6 m / 间隔 1.4 m"),
    (r"^Walkway_Blue$", "markings", "人行通道", "蓝色防滑涂层，宽 0.9 m，白色边线"),
    (r"^Walkway_Edge", "markings", "人行通道边线", "白色，宽 80 mm"),
    (r"^Stall_Line", "markings", "车位线", "白色，宽 100 mm\n车位 2.6 m × 5.35 m"),
    (r"^Arrow_", "markings", "导向箭头", "白色，长 4 m"),
    (r"^Convex_Mirror$", "garage", "广角凸面镜", "直径 700 mm，橙色边框，装于柱面高 2.15 m 处"),
    (r"^Door", "garage", "设备间门", "钢质门 1200×2100 mm"),
    (r"^Exit_Sign$", "signs", "安全出口指示灯", "绿色，常亮"),
    (r"^Canopy_Post", "canopy", "廊架立柱", "白色方钢管 □200×200，立于挡土墙压顶上"),
    (r"^Canopy_Rafter_", "canopy", "廊架横梁", "白色方钢管 □150×320，跨度约 7.5 m，左高右低"),
    (r"^Canopy_Edge", "canopy", "廊架边梁", "白色方钢管 □150×300"),
    (r"^Canopy_Purlin", "canopy", "廊架檩条", "白色方钢管 □100×120"),
    (r"^Canopy_Brace", "canopy", "廊架斜撑", "白色方钢管 □80×80"),
    (r"^Roof_Ground_", "roof", "车库顶板上部铺装", "室外铺装，覆盖车库两侧"),
    (r"^Roof_Deck_", "roof", "顶板覆土绿地", "洞内坡道 / 车库正上方的覆土层"),
    (r"^Ground_", "ground", "室外地面", "室外铺装 / 绿地"),
    (r"^Hedge_Portal$", "green", "洞口上部绿篱", "高 1.35 m"),
    (r"^Bldg_L_Column_", "buildings", "柱廊立柱", "白色方柱 500×500 mm，高 4.4 m（示意）"),
    (r"^Bldg_", "buildings", "周边建筑", "示意体量，非精确建模"),
    (r"^Cabinet_", "buildings", "室外配电箱", "示意"),
]


def classify(ob):
    name = ob.name
    m = re.match(r"^Icon(\d)", name)
    if m:
        i = int(m.group(1))
        lab, info = ICONS.get(i, ("标志", ""))
        return "signs", lab, info
    m = re.match(r"^Tree_(\d+)$", name)
    if m:
        return "green", "乔木", "示意树木，高约 8–10 m"
    if name.startswith("Car_"):
        kind = ob.get("kind", "sedan")
        col = CAR_COLOR.get(ob.get("paint", ""), "")
        label = f"{col}{'SUV' if kind == 'suv' else '轿车'}"
        where = "室外停车位" if name.startswith("Car_Out") else "车库停车位"
        return "cars", label, f"{where}\n车长约 4.8 m"
    for rx, layer, label, info in RULES:
        if re.match(rx, name):
            return layer, label, info
    return "misc", name, ""
