# 画面の向きの診断（当日は使いません。原因切り分け用）
#
# これを main.py として書き込んでリセットし、
# ターミナル（UIFlow2 の下のほう）に出た内容をそのまま貼ってください。
#
# 画面にも「左上」と出ます。その文字が実際に左上にあるかを見てください。

import os
import M5
from M5 import *

def dim(tag):
    try:
        print('{:28s} {} x {}'.format(tag, M5.Lcd.width(), M5.Lcd.height()))
    except Exception as e:
        print('{:28s} 取得できません: {}'.format(tag, e))

print('================ ROTCHECK ================')
print('uname:', os.uname())

# --- 1. M5.begin() の直後 --------------------------------------------------
M5.begin()
dim('1) M5.begin() 直後')

# --- 2. Widgets.setRotation(1) を init の前に ------------------------------
try:
    Widgets.setRotation(1)
    dim('2) Widgets.setRotation(1)')
except Exception as e:
    print('2) Widgets.setRotation 失敗:', e)

# --- 3. M5.Lcd.setRotation(1) を init の前に -------------------------------
#     ★ ここが効けば、答えは「m5ui.init() の前に Lcd を回す」です
try:
    M5.Lcd.setRotation(1)
    dim('3) M5.Lcd.setRotation(1)')
except Exception as e:
    print('3) M5.Lcd.setRotation 失敗:', e)

# --- 4. m5ui.init() のあと --------------------------------------------------
import m5ui
m5ui.init()
dim('4) m5ui.init() 直後')

# --- 5. init のあとに、もう一度回してみる ----------------------------------
try:
    M5.Lcd.setRotation(1)
    dim('5) init 後に Lcd.setRotation(1)')
except Exception as e:
    print('5) 失敗:', e)

# --- 6. この環境にある回転まわりの API を列挙する ---------------------------
print('--- 使える API をさがします ---')
try:
    print('M5.Lcd  :', [x for x in dir(M5.Lcd) if 'otat' in x or 'idth' in x or 'eight' in x])
except Exception as e:
    print('M5.Lcd dir 失敗:', e)
try:
    print('Widgets :', [x for x in dir(Widgets) if 'otat' in x])
except Exception as e:
    print('Widgets dir 失敗:', e)

import lvgl as lv
print('lv 回転系:', [x for x in dir(lv) if 'isplay' in x or 'disp' in x or 'ROTAT' in x.upper()][:20])

d = None
for name in ('display_get_default', 'disp_get_default'):
    if hasattr(lv, name):
        try:
            d = getattr(lv, name)()
            print('lv.' + name + '() ->', d)
            break
        except Exception as e:
            print('lv.' + name + '() 失敗:', e)
if d is not None:
    print('display の回転系:', [x for x in dir(d) if 'rot' in x.lower() or 'res' in x.lower()])
    for nm in ('get_horizontal_resolution', 'get_vertical_resolution'):
        if hasattr(d, nm):
            try:
                print('  ' + nm + '() =', getattr(d, nm)())
            except Exception as e:
                print('  ' + nm + ' 失敗:', e)

# --- 7. 画面に「左上」と出す（目で確認する用）------------------------------
try:
    import lvgl as lv
    page = m5ui.M5Page(bg_c=0x000000)
    m5ui.M5Label('左上', x=10, y=10, text_c=0xffffff, bg_c=0x000000, bg_opa=0,
                 font=lv.AlibabaSans_JP24, parent=page)
    m5ui.M5Label('ROTCHECK', x=10, y=50, text_c=0x5fd3f3, bg_c=0x000000, bg_opa=0,
                 font=lv.AlibabaSans_JP24, parent=page)
    page.screen_load()
    print('7) 画面に「左上」と出しました。実際に左上にありますか？')
except Exception as e:
    print('7) 画面表示に失敗:', e)

print('========== ここまで貼ってください ==========')

while True:
    M5.update()
    import time
    time.sleep_ms(200)
