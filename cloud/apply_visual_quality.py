from pathlib import Path
import sys

root=Path(sys.argv[1])
p=root/"walk.gd"
s=p.read_text(encoding="utf-8")
def change(old,new):
    global s
    if old not in s:
        raise RuntimeError("Expected source fragment missing: "+old[:70])
    s=s.replace(old,new,1)

change('var quality_names = ["Low", "Medium", "High", "Ultra"]',
       'var quality_names = ["流畅", "标准", "高清", "超高", "最高强度", "极致强度", "最终强度", "无限极致"]')
change('get_viewport().scaling_3d_scale = [0.7, 0.85, 1.0, 1.0][i]',
       'get_viewport().scaling_3d_scale = [0.7, 0.85, 1.0, 1.0, 1.0, 1.25, 1.5, 2.0][i]')
change('get_viewport().msaa_3d = [0, 1, 1, 2][i]',
       'get_viewport().msaa_3d = [0, 1, 1, 2, 2, 3, 3, 3][i]')
change('sun.directional_shadow_max_distance = [25.0, 42.0, 64.0, 90.0][i]',
       'sun.directional_shadow_max_distance = [25.0, 42.0, 64.0, 90.0, 90.0, 90.0, 90.0, 90.0][i]')
change('0, 3))','0, 7))') if 'set_level(clampi(int(cfg.get_value("display", "quality", 2)), 0, 3))' not in s else change('set_level(clampi(int(cfg.get_value("display", "quality", 2)), 0, 3))','set_level(clampi(int(cfg.get_value("display", "quality", 2)), 0, 7))')
change('for i in 4: option(quality_names[i]', 'for i in range(quality_names.size()): option(quality_names[i]')
change('b.custom_minimum_size = Vector2(460, 53)', 'b.custom_minimum_size = Vector2(460, 43)')
for en,zh in {
    "Campus Walk":"漫游", "Explore":"自由漫游", "Graphics":"画质设置",
    "Quit":"退出", "Back":"返回", "Paused":"已暂停", "Resume":"继续",
    "Restart":"重新开始", "Lobby":"主菜单", " MENU ":" 菜单 ",
    "Two players   /   LAN":"双人 / 局域网",
    "Clock tower sprint":"计时跑步", "Score attack   /   30 s":"30秒积分挑战",
    "Finish":"完成", "Ready":"准备", "Try again":"再试一次",
    "Left drag: walk    Right drag: look":"左侧拖动：行走    右侧拖动：视角",
    "WASD Walk    Shift Run    F Use    Q Select    V View    Tab Next    Esc Menu":"WASD 行走    Shift 跑步    F 交互    Q 选择    V 视角    Tab 下一项    Esc 菜单"
}.items():
    s=s.replace('"'+en+'"','"'+zh+'"')
s=s.replace('"Graphics     "', '"画质设置     "')
p.write_text(s,encoding="utf-8")

p=root/"interaction.gd"
s=p.read_text(encoding="utf-8")
for en,zh in {
    "Close door":"关门","Open door":"开门","Extend gate":"展开门","Retract gate":"收起门",
    "Study at desk":"在桌前学习","Sit down":"坐下","Rest on upper bunk":"上铺休息",
    "Rest on lower bunk":"下铺休息","Start study timer":"开始学习计时",
    "Stop study timer":"停止学习计时","Stand up":"站起来","Get up":"起身",
    "Stand up   %02d:%02d":"站起来   %02d:%02d","Step clear of the door":"请离开门边",
    "25 min study started":"25分钟学习开始","Timer stopped":"计时已停止",
    "Study complete":"学习完成"
}.items():
    s=s.replace('"'+en+'"','"'+zh+'"')
p.write_text(s,encoding="utf-8")

p=root/"project.godot"
s=p.read_text(encoding="utf-8")
s=s.replace('config/features=PackedStringArray("4.7", "GL Compatibility")','config/features=PackedStringArray("4.7", "Mobile")')
s=s.replace('renderer/rendering_method="gl_compatibility"','renderer/rendering_method="forward_plus"')
s=s.replace('renderer/rendering_method.mobile="gl_compatibility"','renderer/rendering_method.mobile="mobile"')
if 'textures/default_filters/anisotropic_filtering_level=' not in s:
    s+='\ntextures/default_filters/anisotropic_filtering_level=4\n'
if 'rendering_device/fallback_to_opengl3=' not in s:
    s+='\nrendering_device/fallback_to_opengl3=true\n'
p.write_text(s,encoding="utf-8")
print("Applied visual settings and selected UI translations only; no geometry or gameplay changes.")

# Additional interface translations only.
p=root/'walk.gd'
s=p.read_text(encoding='utf-8')
for en, zh in {
  "PAUSED    /    ESC TO RESUME": "暂停 / ESC 继续",
  "SELECT FLOOR": "选择楼层",
  "CANCEL": "取消",
  "LIFT    /    %02d F    [E]": "电梯 / %02d 层 [E]",
  "%02d F": "%02d 层",
  "Host LAN IPv4": "主机局域网 IPv4 地址",
  "%d FPS    /    %d MiB static    /    load %d ms": "%d 帧/秒 / %d MiB 静态内存 / 加载 %d 毫秒",
  "Left room": "已离开房间",
  "Places": "地点",
  "Campus places": "漫游地点",
  "Score attack": "积分挑战",
  "Pass through the mint rings in order.": "按顺序穿过圆环。",
  "Six gates • fastest time wins": "六个圆环 · 用时最短者获胜",
  "30 seconds • 100 points per ring • reverse at each end": "30 秒 · 每环 100 分 · 到达两端后折返",
  "READY     %d": "准备     %d",
  "%05.2f s     %d / 6": "%05.2f 秒     %d / 6",
  "%05.2f s     %d pts": "%05.2f 秒     %d 分",
  "%d points    /    30 s": "%d 分 / 30 秒",
  "%.2f s    /    600 points": "%.2f 秒 / 600 分",
  "LAN sprint": "局域网竞速",
  "Same network   /   UDP 27429": "同一局域网 / UDP 27429",
  "Create room": "创建房间",
  "Join room": "加入房间",
  "Enter the host IP address": "请输入主机 IP 地址",
  "Connection failed": "连接失败",
  "Waiting for player": "等待玩家",
  "Connecting": "正在连接",
  "Cancel": "取消",
  "Two-player sprint": "双人竞速",
  "Waiting for guest to get ready": "等待客人准备",
  "Leave": "离开",
  "Waiting for host": "等待主机",
  "Both players connected": "双方已连接",
  "Start race": "开始竞速",
  "You won": "你赢了",
  "Opponent won": "对手获胜",
  "Disconnected": "连接已断开",
  "    /    %.2f s": " / %.2f 秒"
}.items():
    s=s.replace('"'+en+'"','"'+zh+'"')
p.write_text(s,encoding='utf-8')
