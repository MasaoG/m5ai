# HO-3  サーボを動かす（SG90）
#
# 接続: Grove 変換ケーブル → PORT.B（本体上面の左・黒いコネクター）
#
#   使う線は 2 本だけです。赤と未使用の線は切断・絶縁してあります。
#
#     黒      → ブレッドボードの −レール（GND）
#     信号線  → 330Ω → サーボの橙
#
#   ★信号線の色は変換ケーブルの製品によって異なります★
#   今回使用しているケーブルでは「白」が G26 でした。
#   M5Stack 公式のピンマップでは PORT.B の黄が G26 ですが、
#   変換ケーブルの内部で入れ替わっている製品があります。
#
#   疑わしいときはテスターで実測してください（ファイル末尾を参照）。
#   なお G36 は入力専用なので、そちらに繋いでも何も出力されません。
#
# ★重要★ サーボの電源は M5Stack から取っていません。
#   ブレッドボード上で USB AC アダプターから別に供給しています。
#   M5Stack から出ているのは「信号線」と「GND」の2本だけです。
#
#   ・電源を分ける理由 → サーボの突入電流で M5Stack が再起動するため
#   ・GND だけ繋ぐ理由 → PWM は GND を基準にした電圧変化で情報を伝えるため
#
#   HO-1 で LED の明るさを絞ったのと同じ「電流の話」です。今日 2 回目です。

import os, sys, io
import M5
from M5 import *
import m5ui
import lvgl as lv
from hardware import RGB
from machine import Pin, PWM
import time


page0 = None
lblTitle = None
lblDeg = None
lblUs = None
rgb25 = None
servo = None


# === 校正定数 ===============================================================
# データシート上は 500〜2400µs ですが、個体差でずれます。
# 自分のサーボで両端を探して、この値を書き換えてください。

PULSE_MIN_US = 500
PULSE_MAX_US = 2400

_current = 90


def deg_to_us(deg):
    """角度(0〜180) をパルス幅(µs) に変換する"""
    deg = max(0, min(180, deg))
    return PULSE_MIN_US + (PULSE_MAX_US - PULSE_MIN_US) * deg / 180


def led_gauge(deg):
    """LED バーを角度計として使う。

    HO-1 のバーグラフ課題がそのまま使えます。
    サーボ実機の順番待ちのあいだも、角度の変化を目で追えます。
    """
    n = int(deg * 10 / 180 + 0.5)
    for i in range(10):
        rgb25.set_color(i, 0xff8c00 if i < n else 0x000000)


def show(deg, us):
    """画面に角度とパルス幅を表示する"""
    lblDeg.set_text(str('{:.0f} °'.format(deg)))
    lblUs.set_text(str('パルス幅 {:.0f} µs'.format(us)))


def _write(deg):
    # duty() ではなく duty_ns() を使うこと。
    # duty() は分解能が足りず、サーボの動きがカクつきます。
    servo.duty_ns(int(deg_to_us(deg) * 1000))


def angle(target, step=10, wait_ms=40):
    """段階的に動かす。

    一気に動かすと突入電流が大きくなります。
    10 度ずつ刻むことで電流のピークを抑えます。
    """
    global _current
    target = max(0, min(180, target))
    d = step if target > _current else -step
    while abs(target - _current) > step:
        _current += d
        _write(_current)
        led_gauge(_current)
        show(_current, deg_to_us(_current))
        time.sleep_ms(wait_ms)
    _current = target
    _write(_current)
    led_gauge(_current)
    show(_current, deg_to_us(_current))


def setup():
    global page0, lblTitle, lblDeg, lblUs, rgb25, servo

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

    # 日本語を表示するときは AlibabaSans_JP 系のフォントを使います。
    # font_montserrat_* は欧文専用で、日本語が □ になります。
    # 日本語が使えるのは AlibabaSans_JP24 のみです（サイズは24固定）。
    # font_montserrat_* は欧文専用で、日本語が □ になります。
    lblTitle = m5ui.M5Label("サーボ角度", x=20, y=25,
                            text_c=0x888888, bg_c=0x000000, bg_opa=0,
                            font=lv.AlibabaSans_JP24, parent=page0)
    lblDeg = m5ui.M5Label("-- °", x=20, y=85,
                          text_c=0xffffff, bg_c=0x000000, bg_opa=0,
                          font=lv.AlibabaSans_JP24, parent=page0)
    lblUs = m5ui.M5Label("パルス幅 -- µs", x=20, y=155,
                         text_c=0xff8c00, bg_c=0x000000, bg_opa=0,
                         font=lv.AlibabaSans_JP24, parent=page0)

    # ★これを呼ばないと画面に何も表示されません★
    page0.screen_load()

    rgb25 = RGB(io=25, n=10, type="SK6812")
    rgb25.set_brightness(12)        # 0〜100 のパーセント。12 で十分明るい

    servo = PWM(Pin(26), freq=50)   # PORT.B の白（G26）、50Hz = 周期 20ms

    angle(90)


def loop():
    M5.update()
    for deg in range(0, 181, 10):
        angle(deg)
        time.sleep_ms(120)
    for deg in range(180, -1, -10):
        angle(deg)
        time.sleep_ms(120)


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
# パルス幅と角度の関係
# ===========================================================================
#
#   PWM 周期 20ms（50Hz）のなかで、正パルスの「幅」だけで角度が決まります。
#
#      0.5 ms →   0°
#     1.45 ms →  90°
#      2.4 ms → 180°
#
#   周期は常に 20ms のまま変わりません。変わるのは幅だけです。
#
# ===========================================================================
# サーボが手元にないとき
# ===========================================================================
#
#   実機はチームに 1 セットしかありません。順番待ちのあいだは、
#   servo に関する行をコメントアウトすれば、画面と LED だけで動きます。
#   角度計算とパルス幅の理解は、これで完結します。
#
# ===========================================================================
# 校正のしかた
# ===========================================================================
#
#   1. _write() を直接呼んで、パルス幅を少しずつ変える
#   2. サーボが「これ以上回らない」位置に来たら、そこが端
#   3. その値を PULSE_MIN_US / PULSE_MAX_US に書く
#
#   ★注意★ 「ジー」と鳴り続けたら、すぐ中央に戻してください。
#
#       s.duty_ns(1500000)      # 1500µs = 中央
#
#     この音は、ギヤが可動範囲の端に当たっているのに
#     動こうとし続けている状態です。放置すると摩耗します。
#
#     なお、端を超えても「無音で静止する」個体もあります。
#     その場合は制御回路が範囲外と判断して無視しているだけで、
#     負荷はかかっていません。
#
#   ■ 検証機での実測値（参考）
#
#     SG90   : 400µs で動作、300µs で無反応（無音）
#              2600µs で動作、2700µs で無反応（無音）
#     SG92R  : 2600µs で唸りが発生 ← 同じ値でも個体差があります
#
#     データシートは 500〜2400µs です。実機のほうが広い範囲に
#     反応しますが、教材では安全マージンを取って
#     データシートどおりの値を採用しています。
#
# ===========================================================================
# 改造課題
# ===========================================================================
#
# 1. 湿度を角度にマッピングして湿度計にする（HO-2 と合体）
#
#      def humidity_to_deg(h):
#          return h * 180 / 100
#
# 2. step と wait_ms を変えて、動きの滑らかさがどう変わるか試す
# 3. step=180（一気に動かす）にすると何が起きるか観察する
# 4. 角度に応じて文字色を変える
#
#      lblDeg.set_text_color(0xff3300 if deg > 120 else 0xffffff, 255, 0)
#
# 考えてみよう: なぜ段階的に動かすのでしょうか。
#
# ===========================================================================
# つまずいたら
# ===========================================================================
#
#   M5Stack が再起動する   → 切断したはずの赤線が繋がっていないか
#   サーボが不規則に暴れる → M5Stack の GND が − レールに繋がっているか
#   全く動かない           → AC アダプターの通電、信号線が G26 か
#
#   ■ 信号線がどれか分からないとき
#
#     ケーブルを PORT.B に挿し、WebTerminal で実行します。
#
#       from machine import Pin, PWM
#       s = PWM(Pin(26), freq=50)
#       s.duty_ns(10000000)        # デューティ比 50%
#
#     テスターの黒プローブをケーブルの黒線、赤プローブを他の線に当て、
#     約 1.65V を示す線が G26 です。
#
#     さらに確実を期すなら、比例することを確認します。
#       s.duty_ns(2000000)   → 約 0.33V
#       s.duty_ns(18000000)  → 約 3.0V
#   ジーと鳴り続ける       → 可動範囲を超えている。すぐ止めて校正する
#   画面が真っ黒のまま     → page0.screen_load() を呼んだか
#   日本語が □ になる      → font に font_montserrat_* を指定している
#                            日本語は lv.AlibabaSans_JP24 のみ（サイズ固定）
# ---------------------------------------------------------------------------
