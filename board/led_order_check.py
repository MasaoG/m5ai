# LED の並び順 確認プログラム（HO-1 の前に 1 回だけ動かす調査用）
#
# ---------------------------------------------------------------------------
# 何を調べるためのプログラムか
# ---------------------------------------------------------------------------
#
# Core2 for AWS は、本体の左右の側面に SK6812 が 5 個ずつ、
# 合計 10 個入っています（データ線 G25）。
#
#   rgb25.set_color(番号, 色) の「番号」は 0〜9 です。
#   ところが、この番号がどちらの側面の、上から何番目に対応するかは
#   データシートに書かれていません。実機で確かめるのがいちばん早いです。
#
#   fill_color() で全部を同じ色にすると両側とも光ってしまい、
#   対応が分かりません。1 個ずつ、あるいは半分ずつ色を変えて確かめます。
#
# ---------------------------------------------------------------------------
# 見かた
# ---------------------------------------------------------------------------
#
#   ボタン A を押すと、3 つのモードが切り替わります。
#
#   ■ モード1　1個ずつ順送り（0 → 9）
#       画面に出ている番号と、実際に光っている LED を見比べます。
#       「0 は右側面のいちばん上」のように 10 個ぶんメモしてください。
#
#   ■ モード2　前半 0〜4 ＝ 赤 ／ 後半 5〜9 ＝ 青
#       片側が全部赤、もう片側が全部青になれば、
#       0〜4 と 5〜9 が側面ごとにきれいに分かれていることが分かります。
#       もし片側の中で赤と青が混ざったら、左右交互に並んでいます。
#
#   ■ モード3　0 から順に積み上げ（バーグラフ 0〜10）
#       HO-1 の改造課題や HO-3 の角度計と同じ見え方になります。
#       バーがどちら向きに伸びるかを確認してください。
#
#   番号は画面と USB シリアルの両方に出ます。
#
# ---------------------------------------------------------------------------

import os, sys, io
import M5
from M5 import *
import m5ui
import lvgl as lv
from hardware import RGB
import time


N = 10          # 左5個 ＋ 右5個

OFF  = 0x000000
RED  = 0xff2200
BLUE = 0x0066ff
WARM = 0xff8c00

page0 = None
lblMode = None
lblIdx = None
lblHint = None
rgb25 = None

mode = 1        # 1:順送り  2:前半赤/後半青  3:積み上げ
step = 0        # そのモードの中で今どこまで進んだか


def clear():
    for i in range(N):
        rgb25.set_color(i, OFF)


def show(text):
    lblIdx.set_text(text)
    print(text)              # USB シリアル（PC 側のログ）にも出す


def setup():
    global page0, lblMode, lblIdx, lblHint, rgb25

    M5.begin()

    # ★ 画面の向き ★
    #
    #   ファームのバージョンによって、setRotation() の番号の意味が変わります。
    #
    #     v1.27.0（2026-11-18 以降）… M5.begin() の時点ですでに横向き。
    #                                 ここで setRotation(1) を呼ぶと、
    #                                 わざわざ縦（240x320）に回してしまう。
    #     それ以前のファーム        … setRotation(1) で横向きになる。
    #
    #   そこで番号を決め打ちせず、「横向きでなかったときだけ直す」ようにします。
    #   これならどのファームでも横向きになります。
    #
    #   m5ui.init() の前にやること。LVGL はこの寸法で初期化されます。
    #
    #   確認のしかた:
    #     print(M5.Lcd.width(), M5.Lcd.height())   # 320 240 なら正しい
    #
    if M5.Lcd.width() < M5.Lcd.height():
        M5.Lcd.setRotation(1)

    m5ui.init()

    page0 = m5ui.M5Page(bg_c=0x000000)

    # 日本語を表示できるのは AlibabaSans_JP24 のみです。
    lblMode = m5ui.M5Label("モード1 順送り", x=20, y=25,
                           text_c=0xffffff, bg_c=0x000000, bg_opa=0,
                           font=lv.AlibabaSans_JP24, parent=page0)
    lblIdx = m5ui.M5Label("--", x=20, y=85,
                          text_c=0xff8c00, bg_c=0x000000, bg_opa=0,
                          font=lv.AlibabaSans_JP24, parent=page0)
    lblHint = m5ui.M5Label("ボタンA でモード切替", x=20, y=175,
                           text_c=0x888888, bg_c=0x000000, bg_opa=0,
                           font=lv.AlibabaSans_JP24, parent=page0)
    page0.screen_load()

    rgb25 = RGB(io=25, n=N, type="SK6812")
    rgb25.set_brightness(12)      # 0〜100 のパーセント。12 で十分明るい
    clear()

    print("=== LED の並び順 確認プログラム ===")
    print("N =", N)


def loop():
    global mode, step

    M5.update()

    # --- ボタン A でモードを切り替える ---------------------------------
    if M5.BtnA.wasPressed():
        mode = mode % 3 + 1
        step = 0
        clear()
        lblMode.set_text({1: "モード1 順送り",
                          2: "モード2 前半赤/後半青",
                          3: "モード3 積み上げ"}[mode])
        print("--- モード", mode, "---")
        time.sleep_ms(200)
        return

    # --- モード1: 1個ずつ順送り ----------------------------------------
    if mode == 1:
        clear()
        rgb25.set_color(step, WARM)
        show("番号 {}".format(step))
        step = (step + 1) % N
        time.sleep_ms(700)        # メモを取れるようゆっくり

    # --- モード2: 前半 赤 / 後半 青 ------------------------------------
    elif mode == 2:
        for i in range(N):
            rgb25.set_color(i, RED if i < N // 2 else BLUE)
        show("0〜4=赤  5〜9=青")
        time.sleep_ms(500)

    # --- モード3: 0 から積み上げ ---------------------------------------
    else:
        for i in range(N):
            rgb25.set_color(i, BLUE if i < step else OFF)
        show("点灯 {} 個".format(step))
        step = (step + 1) % (N + 1)
        time.sleep_ms(300)


if __name__ == '__main__':
    try:
        setup()
        while True:
            loop()
    except (Exception, KeyboardInterrupt) as e:
        try:
            m5ui.deinit()
            from utility import print_error_msg
            print_error_msg(e)
        except ImportError:
            print("please update to latest firmware")


# ===========================================================================
# 分かったことの使いみち
# ===========================================================================
#
# ■ HO-1 の「流れる光」課題
#
#     番号の並びが分かっていれば、光がどちら向きに流れるかを
#     狙って書けます。逆向きにしたいときは reversed() を使います。
#
#       for i in range(10):
#           rgb25.set_color(9 - i, ...)
#
# ■ HO-2 のバーグラフ、HO-3 の角度計
#
#     0 側から伸ばすか 9 側から伸ばすかで、見た目の自然さが変わります。
#     「下から積み上がる」ほうが直感的なら、そちら向きに揃えてください。
#
#       def bar(percent, color=0x0078ff):
#           n = int(percent * 10 / 100 + 0.5)
#           for i in range(10):
#               rgb25.set_color(i, color if i < n else 0x000000)
#
# ■ 片側だけ使うという手もあります
#
#     0〜4 と 5〜9 が側面ごとに分かれていれば、
#     「左は温度、右は湿度」のように 2 本の独立したバーとして使えます。
#     アイデアソンの「画面を見なくてもわかる」制約カードに効きます。
#
# ---------------------------------------------------------------------------
# つまずいたら
# ---------------------------------------------------------------------------
#
#   IndexError: bytearray index out of range
#     → set_color() の番号が 10 を超えています。0〜9 です。
#
#   モードが切り替わらない
#     → loop() の先頭で M5.update() を呼んでいるか確認してください。
#       これを呼ばないとボタンの状態が更新されません。
#
#   光っている LED が見つからない
#     → 明るさ 12% ではすりガラスごしに柔らかく光ります。
#       部屋が明るいときは、側面を手で覆うと分かりやすくなります。
# ---------------------------------------------------------------------------
