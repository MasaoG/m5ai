# Plan B  2軸サーボ（生PWM）の信号線特定と校正
#
# PCA9685 を使わず、Core2 の GPIO から直接 2軸を駆動する構成です。
# HO-3 でやったことを、2回やるだけです。
#
# ---------------------------------------------------------------------------
# このスクリプトがやること
#
#   [1] PORT.C の信号線を特定する（テスター不要。サーボの動きで判定）
#   [2] 両軸を中央に置く
#   [3] ボタンで少しずつ動かして、可動範囲の端を見つける
#   [4] 貼り付けられる形で定数を出力する
#
#   ボタン  A = −25µs   C = +25µs   B = 確定して次へ
#
# ---------------------------------------------------------------------------
# 接続
#
#   PORT.B（黒・本体側面）  白 → 330Ω → パン用サーボの信号
#                            黒 → ブレッドボードの −レール
#
#   PORT.C（青・本体側面）  白 → 330Ω → チルト用サーボの信号
#                            黒 → ブレッドボードの −レール
#
#   サーボの電源はブレッドボードから（HO-3 と同じ）
#     赤  → ＋5V レール
#     茶  → −レール
#
#   ★変換ケーブルは黒と白の2本だけ★ 赤は絶対に挿さないこと。
#   ★GND は必ず繋ぐ★ 繋がないとサーボが不規則に暴れます。
#
#   配線図: docs/fig6_planb_pantilt.svg
#
# ---------------------------------------------------------------------------
# 安全について
#
#   このスクリプトは 1500µs（中央）から始まり、25µs ずつしか動きません。
#   いきなり端まで振ることはないので、ギヤを一気に壊す心配はありません。
#
#   ただし「ジー」と鳴り始めたら、そこが限界です。
#   それ以上同じ方向に押さないでください。B で確定して次に進みます。
#
#   ホーンには紙の指示針だけを付けてください。
# ---------------------------------------------------------------------------

import os, sys, io
import M5
from M5 import *
import m5ui
import lvgl as lv
from machine import Pin, PWM
import time


# --- PORT.B は実測で確定済み ---
PAN_PIN = 26

# --- PORT.C は [1] で特定します。候補は2つ ---
TILT_CANDIDATES = (14, 13)      # 白が1番目なら G14。逆なら G13

CENTER_US = 1500
STEP_US = 25
SAFE_LO = 400                   # これ以下は出さない
SAFE_HI = 2600                  # これ以上は出さない

POLL_MS = 10                    # ボタンを見る間隔


page0 = None
lbl1 = None
lbl2 = None
lbl3 = None

pan = None
tilt = None
tilt_pin = None

results = {}


# === ボタン ==================================================================
#
# ★ここが重要★
#
# M5.BtnX.wasPressed() は「押された瞬間」の 1 回しか真になりません。
# つまり M5.update() を呼んだ間隔が空いていると、その隙間に入ったタップは
# まるごと消えます。
#
# そこで
#   ・10ms ごとに必ず M5.update() を呼ぶ
#   ・押されたことを latch（記録）しておき、あとから取り出す
# という形にしています。待ち時間のあいだも取りこぼしません。

_latched = {'A': False, 'B': False, 'C': False}


def pump(ms=0):
    """ms ミリ秒のあいだ、10ms ごとにボタンを見張る。

    time.sleep_ms() の代わりに必ずこれを使うこと。
    sleep している間はボタンを見ていないので、押しても効きません。
    """
    t0 = time.ticks_ms()
    while True:
        M5.update()
        if M5.BtnA.wasPressed():
            _latched['A'] = True
        if M5.BtnB.wasPressed():
            _latched['B'] = True
        if M5.BtnC.wasPressed():
            _latched['C'] = True
        if time.ticks_diff(time.ticks_ms(), t0) >= ms:
            return
        time.sleep_ms(POLL_MS)


def took(name):
    """押されていたら True を返し、記録を消す"""
    if _latched[name]:
        _latched[name] = False
        return True
    return False


def clear_buttons():
    _latched['A'] = False
    _latched['B'] = False
    _latched['C'] = False


def wait_any(names=('B',)):
    """names のどれかが押されるまで待ち、押されたものの名前を返す"""
    clear_buttons()
    while True:
        pump(POLL_MS)
        for n in names:
            if took(n):
                say('    [{}]'.format(n))
                return n


# === 画面と出力 =============================================================

def show(a='', b='', c=''):
    lbl1.set_text(str(a))
    lbl2.set_text(str(b))
    lbl3.set_text(str(c))


def say(s):
    print(s)


def write_us(servo, us):
    """パルス幅(µs)をそのまま出す。安全範囲に丸めます。"""
    us = max(SAFE_LO, min(SAFE_HI, us))
    servo.duty_ns(int(us * 1000))
    return us


# === [1] PORT.C の信号線を特定する ==========================================
#
# 1400〜1600µs の範囲だけを往復させます。
# 中央付近のごく狭い動きなので、どちらのピンに出しても安全です。
#
# ★動かしている間はボタンを見ません。
#   揺れたかどうかは、止まってから聞きます。急がなくて大丈夫です。

def wiggle(p, times=5):
    for _ in range(times):
        write_us(p, 1400)
        pump(400)
        write_us(p, 1600)
        pump(400)
    write_us(p, CENTER_US)
    pump(300)


def find_tilt_pin():
    global tilt, tilt_pin

    say('')
    say('=== [1] PORT.C の信号線をさがす ===')
    say('    チルト側のサーボを見ていてください。')
    say('')

    for pin_no in TILT_CANDIDATES:
        show('[1] 信号線さがし',
             'G{} をゆらします'.format(pin_no),
             '見ていてください')
        say('--- G{} に出力します（約4秒） ---'.format(pin_no))

        p = PWM(Pin(pin_no), freq=50)
        wiggle(p)

        # 止めてから聞く。ここでいくらでも待ちます。
        show('G{} で動きましたか'.format(pin_no),
             'B = はい',
             'C = いいえ（次へ）')
        say('    動きましたか？  B = はい   C = いいえ')

        ans = wait_any(('B', 'C'))

        if ans == 'B':
            write_us(p, CENTER_US)
            tilt = p
            tilt_pin = pin_no
            say('    → チルトの信号線は G{} です'.format(pin_no))
            show('[1] 特定できました',
                 'チルト = G{}'.format(pin_no),
                 'B で次へ')
            wait_any(('B',))
            return True

        # 外れ。ピンを解放して次の候補へ
        p.deinit()
        say('    → G{} ではありませんでした'.format(pin_no))

    # どちらでも動かなかった
    show('[1] 見つかりません',
         '配線を確認してください',
         '電源 / GND / 白線')
    say('')
    say('    両方のピンで動きませんでした。確認してください:')
    say('      ・ブレッドボードに通電しているか')
    say('      ・M5Stack の黒線が −レールに繋がっているか')
    say('      ・白線が 330Ω を通ってサーボの信号に入っているか')
    say('      ・サーボの赤が ＋レール、茶が −レールか')
    return False


# === [2] 中央に置く =========================================================

def center_both():
    say('')
    say('=== [2] 両軸を中央へ ===')
    write_us(pan, CENTER_US)
    write_us(tilt, CENTER_US)
    show('[2] 中央に置きました',
         'パン G26 / チルト G{}'.format(tilt_pin),
         'B で校正へ')
    say('    両方が 1500µs で静止していますか。')
    say('    鳴っている場合は、そこが既に範囲外です。')
    say('    B で次へ')
    wait_any(('B',))


# === [3] 可動範囲をさがす ===================================================

def hunt(servo, name, direction):
    """中央から片側へ、ボタンで少しずつ動かして端を見つける。

    direction = -1 なら下限さがし、+1 なら上限さがし。
    """
    label = '下限' if direction < 0 else '上限'
    us = CENTER_US
    write_us(servo, us)

    say('')
    say('--- {} の{}をさがす ---'.format(name, label))
    say('    A = -25µs   C = +25µs   B = ここで確定')
    say('    「ジー」と鳴ったら、それ以上押さないこと。')

    show('[3] {} の{}'.format(name, label),
         '{} µs'.format(us),
         'A:-25  C:+25  B:確定')

    clear_buttons()
    while True:
        pump(POLL_MS)

        changed = False
        if took('A'):
            us = write_us(servo, us - STEP_US)
            changed = True
        elif took('C'):
            us = write_us(servo, us + STEP_US)
            changed = True
        elif took('B'):
            say('    → {} の{} = {} µs'.format(name, label, us))
            return us

        if changed:
            say('    {} µs'.format(us))
            show('[3] {} の{}'.format(name, label),
                 '{} µs'.format(us),
                 'A:-25  C:+25  B:確定')


def calibrate():
    say('')
    say('=== [3] 可動範囲をさがす ===')

    results['pan_lo'] = hunt(pan, 'パン', -1)
    write_us(pan, CENTER_US)
    pump(400)

    results['pan_hi'] = hunt(pan, 'パン', +1)
    write_us(pan, CENTER_US)
    pump(400)

    results['tilt_lo'] = hunt(tilt, 'チルト', -1)
    write_us(tilt, CENTER_US)
    pump(400)

    results['tilt_hi'] = hunt(tilt, 'チルト', +1)
    write_us(tilt, CENTER_US)


# === [4] 結果を出力する =====================================================
#
# 見つけた端から 100µs の余裕を取ります。
# HO-3 と同じ考え方です。実測は知るためであって、限界まで使うためではありません。

MARGIN_US = 100


def report():
    pl = results['pan_lo'] + MARGIN_US
    ph = results['pan_hi'] - MARGIN_US
    tl = results['tilt_lo'] + MARGIN_US
    th = results['tilt_hi'] - MARGIN_US

    # 両軸をまとめて扱うため、パルス幅の基準は広いほうに合わせます
    lo = min(pl, tl)
    hi = max(ph, th)
    span = hi - lo
    if span <= 0:
        say('範囲が求まりませんでした。やり直してください。')
        return

    def to_deg(us):
        return int(round((us - lo) * 180 / span))

    say('')
    say('===========================================')
    say('  校正結果')
    say('===========================================')
    say('')
    say('  実測した端（鳴り始め / 止まった点）')
    say('    パン    {} 〜 {} µs'.format(results['pan_lo'], results['pan_hi']))
    say('    チルト  {} 〜 {} µs'.format(results['tilt_lo'], results['tilt_hi']))
    say('')
    say('  余裕 {}µs を引いた採用値'.format(MARGIN_US))
    say('    パン    {} 〜 {} µs'.format(pl, ph))
    say('    チルト  {} 〜 {} µs'.format(tl, th))
    say('')
    say('-------------------------------------------')
    say('  以下をコピーして planb_bridge.py に貼る')
    say('-------------------------------------------')
    say('')
    say('TILT_PIN = {}'.format(tilt_pin))
    say('')
    say('PULSE_MIN_US = {}'.format(lo))
    say('PULSE_MAX_US = {}'.format(hi))
    say('')
    say('PAN_LIMIT  = ({}, {})'.format(to_deg(pl), to_deg(ph)))
    say('TILT_LIMIT = ({}, {})'.format(to_deg(tl), to_deg(th)))
    say('')
    say('-------------------------------------------')
    say('  AI のスキーマにはこの範囲を書く')
    say('-------------------------------------------')
    say('')
    say("  pan:  {{ type: 'integer', minimum: {}, maximum: {} }},".format(
        to_deg(pl), to_deg(ph)))
    say("  tilt: {{ type: 'integer', minimum: {}, maximum: {} }}".format(
        to_deg(tl), to_deg(th)))
    say('')
    say('===========================================')

    show('[4] 完了',
         'P {}-{} / T {}-{}'.format(to_deg(pl), to_deg(ph),
                                    to_deg(tl), to_deg(th)),
         'ターミナルを見て')


# === setup / main ===========================================================

def setup():
    global page0, lbl1, lbl2, lbl3, pan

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
    lbl1 = m5ui.M5Label("Plan B 校正", x=15, y=30,
                        text_c=0xffffff, bg_c=0x000000, bg_opa=0,
                        font=lv.AlibabaSans_JP24, parent=page0)
    lbl2 = m5ui.M5Label("", x=15, y=100,
                        text_c=0xff8c00, bg_c=0x000000, bg_opa=0,
                        font=lv.AlibabaSans_JP24, parent=page0)
    lbl3 = m5ui.M5Label("", x=15, y=170,
                        text_c=0xaaaaaa, bg_c=0x000000, bg_opa=0,
                        font=lv.AlibabaSans_JP24, parent=page0)
    page0.screen_load()

    pan = PWM(Pin(PAN_PIN), freq=50)
    write_us(pan, CENTER_US)

    say('')
    say('===========================================')
    say('  Plan B  2軸サーボの校正')
    say('  A:-25µs   C:+25µs   B:確定して次へ')
    say('===========================================')
    say('')
    say('  B を押すとはじまります。')
    say('  ボタンが効かないときは、画面の下の帯を')
    say('  しっかり触ってください（タッチ式です）。')

    show('Plan B 校正', 'B ではじめます', 'A:-25 C:+25 B:確定')
    wait_any(('B',))


if __name__ == '__main__':
    try:
        setup()
        if find_tilt_pin():
            center_both()
            calibrate()
            report()
        # 終わったら中央で静止させたまま待機
        while True:
            pump(200)
    except (Exception, KeyboardInterrupt) as e:
        try:
            # 止めるときは必ず中央に戻してから
            if pan:
                write_us(pan, CENTER_US)
            if tilt:
                write_us(tilt, CENTER_US)
        except Exception:
            pass
        try:
            m5ui.deinit()
            from utility import print_error_msg
            print_error_msg(e)
        except ImportError:
            print("please update to latest firmware")


# ===========================================================================
# つまずいたら
# ===========================================================================
#
#   ボタンが反応しない
#     → Core2 のボタンは画面下の「タッチ領域」です。物理ボタンではありません。
#       画面の下端の帯を、指の腹でしっかり触ってください。
#       それでも駄目なら、ターミナルに [B] と出るか見てください。
#       出ていれば押せています（画面の更新だけが遅れています）。
#
#   [1] でどちらのピンでも動かない
#     → 通電しているか。黒線が −レールに入っているか。
#       330Ω が浮いていないか。サーボの赤/茶の向き。
#
#   サーボが不規則に暴れる
#     → GND が共通になっていません。これが最頻出です。
#
#   M5Stack が再起動する
#     → 赤線が挿さっています。切ったはずのケーブルを確認。
#
#   「ジー」と鳴り続ける
#     → 可動範囲外です。反対向きのボタンを押して戻してください。
#
#   画面が真っ黒
#     → page0.screen_load() を呼んだか
#
# ===========================================================================
# ボタンを使わずに進めたいとき
# ===========================================================================
#
#   ターミナルだけでも校正できます。
#
#     from machine import Pin, PWM
#     import time
#
#     PAN  = PWM(Pin(26), freq=50)
#     TILT = PWM(Pin(14), freq=50)      # ← 特定したピン
#
#     def sweep(s, start=1500, stop=900, step=-25, wait=700):
#         us = start
#         while (step < 0 and us >= stop) or (step > 0 and us <= stop):
#             print(us)
#             s.duty_ns(us * 1000)
#             time.sleep_ms(wait)
#             us += step
#         s.duty_ns(1500 * 1000)
#
#     sweep(PAN, 1500, 900, -25)        # 下限さがし
#     sweep(PAN, 1500, 2300, +25)       # 上限さがし
#
#   鳴ったり止まったりしたら Ctrl+C。
#   直前に表示されていた値が限界です。
# ---------------------------------------------------------------------------
