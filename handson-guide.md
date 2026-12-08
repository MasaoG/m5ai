# ハンズオン手順書

**M5Stack Core2 for AWS ＋ Chrome Prompt API**

---

## 0. この手順書について

### コードの置き場所

**今日使うコードは、すべてここにあります。**

> **https://github.com/MasaoG/m5ai/tree/main/board**

**打ち込まずにコピーしてください。** タイピングの練習の日ではありません。
写し間違いを探す時間は、何も生みません。

| | やり方 |
|---|---|
| **コピーする** | ファイルを開いて、右上の **Raw**（または「Copy raw file」アイコン）を押す。そこから全選択してコピーします |
| **貼り付ける** | UIFlow2 のエディターで **全部消してから**貼る。古い行が残っていると動きません |

> ⚠️ **GitHub の画面上の文字を直接ドラッグして選ばないでください。**
> 行番号まで一緒にコピーされて、Python が必ずエラーになります。
> 必ず **Raw** を経由してください。

> ⚠️ **貼り付けたあと、インデント（行頭の空白）が崩れていないか見てください。**
> エディターによっては、貼り付け時に自動で字下げを足すことがあります。
> Python は字下げで構造が決まるので、ここが崩れると動きません。

### ただし 🔧 改造課題は、手で書いてください

**本編のコードはコピーで構いません。改造課題だけは、自分で打ってください。**
どれも 3〜5 行です。

写すと読み飛ばせますが、打つと読まざるを得ません。
**今日いちばん身につくのは、この 3〜5 行のほうです。**

サンプル解答は `board/answers/` にありますが、**まず自分で書いてから**開いてください。

### 記号

| 記号 | 意味 |
|---|---|
| ✅ | 確認ポイント。ここが通れば次に進んでよい |
| ⚠️ | 事故につながる注意。必ず守る |
| 🔧 | 改造課題。動いたら挑戦する |
| 💬 | 隣の人に説明してみる |

### 進め方

各ハンズオンは **「動かす → 1箇所だけ改造する → 隣の人に説明する」** の3ステップです。3つ目を飛ばさないでください。説明できて初めて理解したことになります。

早く終わった人は、周りで詰まっている人を手伝ってください。教えるのが最も効率のよい復習です。

### 全体を通しての約束

**⚠️ 約束1: IDE と AIページは同時に繋げません**

シリアルポートは1つのアプリしか掴めません。UIFlow2 / ViperIDE が繋がっている間は、自作のWebページから接続できません（逆も同じ）。

> **切り替え手順**
> IDE の「Disconnect」を押す → AIページの「接続」を押す
> AIページの「切断」を押す → IDE の「Connect」を押す

「接続できません」と言われたら、まずこれを疑ってください。

**⚠️ 約束2: Grove 変換ケーブルは黒と白の2本だけです**

赤（5V）と黄は、運営が事前に切断・絶縁しています。**復活させないでください。** 赤を繋ぐと外部電源と M5Stack の 5V が衝突し、ボードが再起動します。

**⚠️ 約束3: 通電は最後です**

配線をすべて終えてから、USB AC アダプターをコンセントに挿してください。

---

## 準備するもの

### 全員

- ノートPC（Chrome 148 以上）
- M5Stack Core2 for AWS ＋ USB-C ケーブル
- ENV Ⅲ Unit ＋ Grove ケーブル
- セルフパワー USB ハブ（4人に1台を共有）

### チームで共有

- サーボセット（ブレッドボード組み立て済み ＋ SG90 ＋ USB AC アダプター）
- Pan-Tilt リグ（全体で1台・予約制）

---

# HO-0　環境確認

**所要 30分（Day1 午前 11:00-11:30）**

**事前準備でやったことを、会場の回線でもう一度確かめるだけです。** 新しい作業はありません。

ここが全員通らないと以降が進みません。少しでも想定外の表示が出たら、**すぐ手を挙げてください。**

> **運営向けの注記。** 旧版ではここで `chrome://version` と DevTools の Console を叩かせ、AIブリッジページで AI に挨拶させていました。**事前準備ページ（`setup.html`）が同じ判定を全部やるので、重複を削りました。** 参加者は同じページを事前に一度使っているので、説明も要りません。
>
> **直後が昼食です。** 通らなかった人は、**昼休みのあいだに技術サポート2名が巻き取ってください。** メンターはチームのテーブルに座ります（`mentor-guide.md` フェーズ1）。

## 手順

### 1. 事前準備のページで、もう一度確認する

事前準備で使っていただいたページと同じものを開きます。

> **https://masaog.github.io/m5ai/setup.html**

**手順2の「準備を開始する」を押してください。** それだけです。

**✅ 確認**
- [ ] ボタンが **「準備できています」** に変わる
- [ ] 下の表の **「ブラウザー」と「AIの状態」が両方とも OK**

> **なぜ事前にやったことをもう一度やるのか。**
> Chrome やモデルが更新されると、**一度ダウンロード済みでも未準備の状態に戻ることがあります。** 空き容量が 10GB を下回った場合も、モデルは自動的に削除されます。**先週動いていても、今日動くとは限りません。** ここで気づけば交換できますが、HO-5 で気づくと1時間が無駄になります。

**「準備できました」以外が出たら、手を挙げてください。** 表示によって対応が違います。

| 表示 | 何が起きているか | その場での対応 |
|---|---|---|
| **Chrome を更新してください** | バージョンが 148 未満 | 更新するか、貸出 PC に交換 |
| **この端末では利用できません** | GPU / メモリーの条件を満たしていない | **貸出 PC に交換します** |
| **ダウンロードが始まった** | モデルが消えている | **そのまま待たず、まず手を挙げてください。** 会場の回線では時間がかかります |

> **⚠️ 運営へ: 再ダウンロードが2人以上同時に出たら、待たずに貸出 PC へ交換してください。** 約4GB × 人数を会場回線で落とすと、30分では終わりません。1人だけなら待たせても構いません。

### 2. ボードを接続する

1. USB ハブ経由で Core2 を PC に接続する
2. Core2 の電源が入り、画面が光ることを確認する
3. ブラウザーで UIFlow2 Web IDE（`uiflow2.m5stack.com`）を開く
4. 「Connect」を押し、ポート一覧から Core2 を選ぶ

**✅ 確認**
- [ ] IDE に Core2 が接続され、画面に「Connected」相当の表示が出る

## つまずいたら

| 症状 | 確認すること |
|---|---|
| ポート一覧に何も出ない | ①ケーブルがデータ通信対応か（充電専用では認識しません） ②**CP210x ドライバーが入っているか**（事前準備の手順3）。入っていなければ**手を挙げてください** |
| ポート一覧に出るが繋がらない | 別のタブで IDE を開いていないか |
| Core2 の電源が入らない | USB ハブの AC アダプターが挿さっているか |
| setup.html が「準備できました」にならない | ページの「うまくいかないとき」を開く。**ディスクの空き容量不足が最多です** |

---

# HO-1　Lチカ（LED バー）

**所要 25分 ／ ねらい: 開発サイクルを体で覚える**

本体の左右の側面には、**フルカラー LED が 5 個ずつ、合計 10 個**入っています。すりガラス状の導光材と組み合わさっていて、柔らかく光ります。

```
データ線: G25 ／ 個数: 10 個（SK6812）
```

G25 は、あとで使う PORT.A（センサー）とも PORT.B（サーボ）ともぶつかりません。

> **Lチカとは何か**
> 「LED を点滅させること」ではありません。**一定の周期で状態を切り替えること**です。あとで扱うサーボの PWM も、考え方は同じです。

## ⚠️ 最初に読むこと — 明るさの上限

`set_brightness()` は **0〜100 のパーセント**です。**12% で十分明るく、発熱もほとんどありません。**

### 計算では危ない、でも実測では平気だった

SK6812 は 1 個で最大 60mA 流れます。**10 個を白（`0xffffff`）で 100% 点灯すると 600mA。** Core2 の入力仕様は 5V @ 500mA なので、**計算上は超えます。** 白は R・G・B すべてが点くため、緑単色の 3 倍です。

**ところが実測では、発熱もリセットも起きませんでした。**

データシートの 60mA は「最大値」であって、実際の消費はそれより小さいためです。

### それでも 12% を使う理由

1. **100% は明るすぎて直視できません**
2. **計算上の余裕を持たせておくため**

「計算では危ないが、実測では平気だった」という差は、ハードウェアを扱うとよく出会います。**どちらか一方だけを見て判断せず、両方を知ったうえで余裕のある値を選ぶ**のが実務の考え方です。

> この話は、このあとの **HO-3（サーボの電源）** でもう一度出てきます。そちらは実測でも問題が起きる側の例です。

これは HO-3 で扱う「サーボの電源を分ける話」と同じ問題です。**部品を足すときは、いつも電流を気にする必要があります。** 今日の午後だけで 2 回出てくるので、覚えて帰ってください。

## 手順

### 1. ハードウェアを追加してブロックで組む

1. 左のハードウェア一覧から **Built-in Hardware Module → RGB** を追加
2. **setup** に「内蔵ハードウェアの初期化」と「RGB の初期化」を入れる
3. RGB の初期化ブロックで **IO = 25 / number = 10 / type = SK6812**
   → `rgb25` という変数ができます（変数名は IO 番号から自動で決まります）
4. **loop** に以下を並べる

```
rgb25 輝度を設定
rgb25 をすべて設定:色 → 緑
500 ミリ秒停止
rgb25 をすべて設定:色 → 消灯
500 ミリ秒停止
```

### 2. 生成された Python を読む

画面右上の切り替えで Python 表示にします。ブロックがどんなコードになったかを必ず見てください。**以降、この生成コードが正解の見本です。**

### 3. 生成されたコードを読む

```python
import os, sys, io
import M5
from M5 import *
import m5ui
import lvgl as lv
from hardware import RGB
import time

page0 = None
rgb25 = None

def setup():
    global page0, rgb25
    M5.begin()
    if M5.Lcd.width() < M5.Lcd.height():   # ← 下の注意を読んでください
        M5.Lcd.setRotation(1)
    m5ui.init()
    page0 = m5ui.M5Page(bg_c=0xffffff)
    rgb25 = RGB(io=25, n=10, type="SK6812")
    rgb25.set_brightness(12)          # 明るさは 1 回でよい

def loop():
    global page0, rgb25
    rgb25.fill_color(0x33ff33)        # 緑
    time.sleep_ms(500)
    rgb25.fill_color(0x000000)        # 消灯
    time.sleep_ms(500)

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
```

**✅ 確認**
- [ ] 側面の LED が 0.5 秒ごとに緑と消灯で切り替わる
- [ ] 本体が熱くならない

## 押さえておくこと

### `setup()` と `loop()` に分かれている

| | 役割 |
|---|---|
| `setup()` | 準備。1 回だけでよいこと（初期化、明るさの設定） |
| `loop()` | 本番。繰り返したいこと |

ブロックの並びがそのまま関数になっています。**「1 回でよいことは `setup()` に」**が原則です。明るさの設定を `loop()` に置いても動きますが、毎回同じ値を設定し直すことになります。

### 色は 16 進数で指定する

`0x33ff33` は R=`0x33`、G=`0xff`、B=`0x33` という意味です。ブロックの「palette 緑」がこの値でした。

```
0xff0000 赤   0x00ff00 緑   0x0000ff 青
0xffffff 白   0x000000 消灯
```

### 全部まとめて / 1 個ずつ

| 関数 | 動き |
|---|---|
| `fill_color(色)` | 10 個すべてを同じ色に |
| `set_color(番号, 色)` | 指定した 1 個だけ |
| `set_brightness(値)` | 明るさ |

## 🔧 改造課題

1. 点滅間隔を 100 ミリ秒にする
2. 色を白（`0xffffff`）にして、明るさを少しずつ上げるとどうなるか観察する（**熱くなったらすぐ戻す**）
3. **1 個ずつ順番に光らせる**（流れる光）
4. ボタン A を押している間だけ光らせる
5. **★ HO-2 につながる課題 ★ 10 個をバーグラフとして使う**

5番目が本命です。0〜100% を、光る個数 0〜10 個で表します。

```python
def bar(percent, color=0x0078ff):
    n = int(percent * 10 / 100 + 0.5)
    for i in range(10):
        rgb25.set_color(i, color if i < n else 0x000000)
```

次の HO-2 で湿度を読んだら、これに繋いでみてください。**画面を見なくても状態が分かる出力**になります。アイデアソンで「画面を見なくてもわかる」の制約カードを引いたチームは、これがそのまま使えます。

💬 明るさの設定を `setup()` に置くのと `loop()` に置くのとで何が違うか、隣の人に説明してみてください。

> 📄 **サンプル解答: `board/answers/ex1_led.py`** — 課題1〜5 が全部入っています。ボタン C でモードを切り替えます（課題4 でボタン A を使うため）。**まず自分で書いてみてから**開いてください。

---

# HO-2　温湿度センサーを読む

**所要 40分 ／ ねらい: I2C でセンサーから値を取る**

## 接続

ENV Ⅲ Unit を **PORT.A（本体上部・赤いコネクター）** に Grove ケーブルで接続します。

> **PORT.A は 黄=G32(SDA) / 白=G33(SCL)** です。本体上面の PORT.B / PORT.C とは別なので、間違えないでください。
>
> ENV Ⅲ 側も 黄=SDA / 白=SCL なので、ケーブルをそのまま挿せば繋がります。

## 手順

### 1. まずスキャンする

コードを書く前に、**センサーがバス上に見えているか**を確認します。ここを飛ばすと、配線ミスなのかコードのミスなのか分からなくなります。

```python
from machine import I2C, Pin

i2c = I2C(0, scl=Pin(33), sda=Pin(32), freq=100000)   # Core2 PORT.A
print([hex(a) for a in i2c.scan()])
```

**✅ 確認**
- [ ] 出力が **`['0x44', '0x70']`** になっている

`0x44` が温湿度センサー（SHT30）、`0x70` が気圧センサー（QMP6988）です。ENV Ⅲ の中に2つのチップが入っています。

`[]`（空）が返る場合は配線を確認してください。PORT.B に挿していませんか。

### 2. 温湿度を読む

```python
from machine import I2C, Pin
import time

i2c = I2C(0, scl=Pin(33), sda=Pin(32), freq=100000)
ADDR = 0x44

def read_sht30():
    i2c.writeto(ADDR, b'\x2C\x06')     # 単発測定・高精度モード
    time.sleep_ms(20)                   # 測定完了を待つ
    d = i2c.readfrom(ADDR, 6)           # 温度2 + CRC1 + 湿度2 + CRC1
    t_raw = d[0] << 8 | d[1]
    h_raw = d[3] << 8 | d[4]
    t = -45 + 175 * t_raw / 65535
    h = 100 * h_raw / 65535
    return t, h

while True:
    t, h = read_sht30()
    print('{:.1f}C  {:.1f}%'.format(t, h))
    time.sleep(1)
```

**✅ 確認**
- [ ] 1秒ごとに温度と湿度が表示される
- [ ] **センサーに息を吹きかけると湿度が上がる**（値が本物である証拠）

2つ目が大事です。数字が出ているだけでは、センサーが動いているとは限りません。

## 読み解きのポイント

`b'\x2C\x06'` はセンサーに送る **コマンド** です。`-45 + 175 * raw / 65535` はデータシートに書かれている **変換式** です。

つまりセンサーは「魔法の箱」ではなく、**決められた番地に決められたコマンドを送ると、決められた形式で返してくる部品**です。ライブラリは、この定型作業を代わりにやってくれているだけです。

## 🔧 改造課題

1. 温度が 26℃ 以上なら LED を赤、未満なら青にする（HO-1 の成果を再利用）
2. **★おすすめ★ 湿度を LED バーグラフで表す**（HO-1 の課題5 と合体させます）

```python
from hardware import RGB

rgb25 = RGB(io=25, n=10, type="SK6812")
rgb25.set_brightness(12)

def bar(percent, color=0x0078ff):
    n = int(percent * 10 / 100 + 0.5)
    for i in range(10):
        rgb25.set_color(i, color if i < n else 0x000000)

while True:
    t, h = read_sht30()
    bar(h)                 # 湿度が上がると光る数が増える
    time.sleep(1)
```

息を吹きかけて、光る数が増えることを確かめてください。**画面を見なくても湿度が分かる出力**になりました。

3. 温度と湿度を画面に文字で表示する
4. `time.sleep(1)` を `time.sleep(0.1)` に変えるとどうなるか試す（`sleep_ms(20)` の意味を考えてみてください）

💬 なぜ測定コマンドを送ったあとに 20ms 待つ必要があるのか、説明してみてください。

> 📄 **サンプル解答: `board/answers/ex2_env.py`** — 課題1〜4。ボタン C でモード切替、課題4 ではボタン A で 1秒 ⇄ 0.1秒 を切り替えます。

## つまずいたら

| 症状 | 確認すること |
|---|---|
| `IndexError: bytearray index out of range` | `set_color()` の番号が LED の個数を超えている。10個なら 0〜9 |
| `scan()` が `[]` | PORT.A に挿さっているか。ケーブルの差し込みが浅くないか |
| `OSError: [Errno 19]` | アドレスが違う。`scan()` の結果を見直す |
| 値が `-45.0 / 0.0` のまま | 待ち時間が足りない。`sleep_ms(20)` を確認 |
| 湿度が 100% を超える | 変換式のタイプミス（`65535` が `65536` になっていないか） |

---

# HO-3　サーボを動かす

**所要 40分 ／ ねらい: パルス幅で角度を指定する・電源とGNDを理解する**

**サーボは1人1セットあります。最初から実機で進めます。**

## 冒頭10分（全体）— なぜ電源を分けるのか

運営が組み立てたブレッドボードの実物を見ながら説明を聞いてください。

**要点1: サーボの電源は M5Stack から取れません。**
サーボが動き出す瞬間に大きな電流が流れ、M5Stack の電圧が下がって再起動します（ブラウンアウト）。だから電源は USB AC アダプターから別に取ります。

**要点2: でも GND だけは繋ぎます。**
PWM 信号は「GND を基準にした電圧の変化」で情報を伝えています。基準点が共有されていないと、サーボから見て信号の電圧が何 V なのか分からず、指令と無関係に動きます。

**要点3: 330Ω は保険です。**
マイコンの出力ピンを守るための直列抵抗です。サーボの信号入力はハイインピーダンスなので、波形には影響しません。

## 接続する

1. サーボの3ピンコネクターを、ブレッドボードのピンヘッダーに挿す（**橙 赤 茶** の並びを確認）
2. Grove 変換ケーブルを **PORT.B（本体上面の左・黒いコネクター）** に挿す
3. **最後に** USB AC アダプターをコンセントに挿す

**⚠️ ホーンには紙の指示針だけを付けてください。** 車輪やアームは付けません。指を挟まないよう、机の上に置いた状態で動かします。

## コードを動かす

```python
from machine import Pin, PWM
import time

servo = PWM(Pin(26), freq=50)    # PORT.B の白 = G26

PULSE_MIN_US = 500
PULSE_MAX_US = 2400
_current = 90

def deg_to_us(deg):
    deg = max(0, min(180, deg))
    return PULSE_MIN_US + (PULSE_MAX_US - PULSE_MIN_US) * deg / 180

def _write(deg):
    servo.duty_ns(int(deg_to_us(deg) * 1000))

def angle(target, step=10, wait_ms=40):
    """突入電流を抑えるため段階的に動かす"""
    global _current
    target = max(0, min(180, target))
    d = step if target > _current else -step
    while abs(target - _current) > step:
        _current += d
        _write(_current)
        time.sleep_ms(wait_ms)
    _current = target
    _write(_current)

angle(90)
time.sleep(1)
angle(0)
time.sleep(1)
angle(180)
```

> **⚠️ `duty()` ではなく `duty_ns()` を使います。** 古い `duty()`（0〜1023）は分解能が足りず、サーボの動きがカクつきます。

**✅ 確認**
- [ ] サーボが 90° → 0° → 180° と動く
- [ ] 動作中に **M5Stack の画面が消えない**（消えるなら電源系の配線ミス）
- [ ] 動きがカクカクしていない

## パルス幅と角度の関係

```
PWM 周期 20 ms（50 Hz）のなかで、
正パルスの「幅」だけで角度が決まる

  0.5 ms →   0°
 1.45 ms →  90°
  2.4 ms → 180°
```

周期は常に 20ms のまま変わりません。**変わるのは幅だけ**です。

画面と LED バーにも角度とパルス幅を出しておくと、いま何 µs を送っているかが目で追えます（`board/ho3_servo.py` を参照）。

## 自分のサーボを校正する

**ここは全員が自分の個体で必ずやってください。** データシート上は 500〜2400µs ですが、**個体差でずれます。**

1. `_write()` を直接呼んで、パルス幅を少しずつ変えてみる
2. サーボが「これ以上回らない」位置に来たら、そこが端
3. その値を `PULSE_MIN_US` / `PULSE_MAX_US` に書く

**⚠️ 「ジー」と鳴り続けたら、すぐ中央に戻してください。**

```python
s.duty_ns(1500000)    # 1500µs = 中央
```

この音は、ギヤが端に当たっているのに動こうとし続けている状態です。放置すると摩耗します。

> 端を超えても**無音で静止する**個体もあります。その場合は制御回路が範囲外と判断して無視しているだけで、負荷はかかっていません。**同じ値でも個体によって挙動が違います。**

**✅ 確認**
- [ ] 自分のサーボの反応範囲を書き留めた
- [ ] 隣の人の値と比べてみた（違っていれば、それが個体差です）

最後の項目をぜひやってください。**「データシートに書いてある値がそのまま使えるとは限らない」**という感覚は、自分で測って初めて身につきます。

### 実測しても、教材の値は変えません

検証機での実測例です。

| | 下限 | 上限 |
|---|---|---|
| データシート | 500µs | 2400µs |
| **実測（SG90）** | **400µs** | **2600µs** |

実機のほうが広い範囲に反応しました。それでも `PULSE_MIN_US = 500` / `PULSE_MAX_US = 2400` のまま使います。

**なぜだと思いますか。**

理由は3つあります。**①個体差**があり、全員のサーボが同じ範囲とは限りません。**②端では動作が不正確**になりがちです。**③0〜180度の割り当てが変わる**ので、同じ「90度」でも指す向きがずれてしまいます。

**実測は「知るため」であって、「限界まで使うため」ではありません。**

## 🔧 改造課題

1. 湿度を角度にマッピングして、実際の湿度計メーターにする
2. `step` と `wait_ms` を変えて、動きの滑らかさがどう変わるか試す
3. `step=180`（＝一気に動かす）にすると何が起きるか観察する

💬 なぜ段階的に動かすのか、説明してみてください。

> 📄 **サンプル解答: `board/answers/ex3_servo.py`** — 課題1〜3。課題3（一気に動かす）では Core2 が再起動することがありますが、**それが観察対象です。**

## つまずいたら

| 症状 | 第一容疑 |
|---|---|
| **M5Stack が再起動する** | 切断したはずの赤線が繋がっている |
| **電源は正常なのに無反応** | 信号線の色が違う。テスターで実測する |
| **サーボが不規則に暴れる** | M5Stack の GND がブレッドボードの − レールに繋がっていない |
| 全く動かない | AC アダプターが通電していない／信号線が G26 でない |
| ジーと鳴り続ける | 可動範囲を超えている。すぐ止めて校正する |
| 動きがカクつく | `duty()` を使っている。`duty_ns()` に変える |

---

# HO-4　ブラウザーとボードを繋ぐ

**所要 45分 ／ ねらい: プロトコルを設計して2つの世界を繋ぐ**

このハンズオンが技術的な山場です。

> **完成形は `docs/fig7_ho4_complete.svg` です。** 先に一度見てから始めると、どこへ向かっているかが分かります。

## 考え方

PC 側の Chrome とボードは、**USB シリアル**という1本の細い管で繋がっています。この管を通せるのは文字だけです。そこで「何を、どんな形式で流すか」を先に決めます。

今回は **1行に1つの JSON（JSON Lines）** で統一します。

```
ボード → PC:  {"t":25.3,"h":48.1,"btn":0}
PC → ボード:  {"servo":120,"msg":"換気推奨"}
```

改行が「1件の終わり」を意味します。これを決めておかないと、途中まで届いたデータと次のデータが混ざります。

## 手順

### 1. ボード側のコードを `main.py` として保存する

> **ここで初めて「保存」します。** HO-1〜HO-3 は実行するだけで、ボードには何も書き込まれていません。`main.py` として保存すると、**次に電源を入れたときに自動で走る**ようになります。
>
> 消したくなったら、**Web Terminal → File → `/flash` の `main.py` の Delete** です。**`boot.py` は消さないでください。**

```python
import sys, select, json, time
from machine import I2C, Pin, PWM
import M5
from M5 import Widgets

M5.begin()

# --- センサー（HO-2） ---
i2c = I2C(0, scl=Pin(33), sda=Pin(32), freq=100000)
def read_sht30():
    i2c.writeto(0x44, b'\x2C\x06')
    time.sleep_ms(20)
    d = i2c.readfrom(0x44, 6)
    t = -45 + 175 * (d[0] << 8 | d[1]) / 65535
    h = 100 * (d[3] << 8 | d[4]) / 65535
    return t, h

# --- サーボ（HO-3） ---
servo = PWM(Pin(26), freq=50)
PULSE_MIN_US, PULSE_MAX_US = 500, 2400
_current = 90
def _write(deg):
    deg = max(0, min(180, deg))
    us = PULSE_MIN_US + (PULSE_MAX_US - PULSE_MIN_US) * deg / 180
    servo.duty_ns(int(us * 1000))
def angle(target, step=10, wait_ms=40):
    global _current
    target = max(0, min(180, target))
    d = step if target > _current else -step
    while abs(target - _current) > step:
        _current += d
        _write(_current)
        time.sleep_ms(wait_ms)
    _current = target
    _write(_current)

def show(msg):
    Widgets.fillScreen(0x000000)
    M5.Lcd.setCursor(10, 100)
    M5.Lcd.print(msg)

# --- メインループ ---
poller = select.poll()
poller.register(sys.stdin, select.POLLIN)
last = 0
angle(90)

while True:
    # PC からのコマンドを受け取る
    if poller.poll(0):
        try:
            cmd = json.loads(sys.stdin.readline())
            if 'servo' in cmd:
                angle(cmd['servo'])
            if 'msg' in cmd:
                show(cmd['msg'])
        except Exception:
            pass

    # 1秒ごとにセンサー値を送る
    if time.ticks_diff(time.ticks_ms(), last) > 1000:
        last = time.ticks_ms()
        t, h = read_sht30()
        print(json.dumps({'t': round(t, 1), 'h': round(h, 1)}))
```

### 2. IDE を切断する

**⚠️ ここが重要です。**

1. コードを `main.py` として保存する
2. ボードの電源を入れ直す（リセットボタンを押す）
3. **IDE の「Disconnect」を押す**

`main.py` は電源投入時に自動実行されます。IDE が繋がったままだと、次の手順でページから接続できません。

### 3. AIブリッジページから接続する

**ここで初めて「AIブリッジページ」（`index.html`）を使います。** 事前準備で使った `setup.html` とは別のページです。画面の上に **「AIブリッジ」** と出ているのが目印です。

1. AIブリッジページを開く（配布された URL）
2. 「接続」ボタンを押す
3. ポート一覧から Core2 を選ぶ

**✅ 確認**
- [ ] ページ上に温度と湿度が 1 秒ごとに更新表示される
- [ ] ページのスライダーを動かすとサーボが追従する
- [ ] ページのテキスト欄に文字を入れて送ると、Core2 の画面に表示される

## 押さえておくこと

### `requestPort()` はクリックからしか呼べません

```js
// これは動きません（ページ読み込み時の自動接続）
window.onload = () => navigator.serial.requestPort();

// これは動きます（ユーザーのクリックが起点）
button.onclick = () => navigator.serial.requestPort();
```

ブラウザーは「ユーザーが意図した操作」でないと、デバイスへのアクセスを許可しません。**これは Web API 全体に共通する権限モデル**です。カメラもマイクも同じです。

### 受信は「溜めてから切る」

```js
buf += value;                       // 届いた分を溜める
let i;
while ((i = buf.indexOf('\n')) >= 0) {   // 改行があるだけ取り出す
  const line = buf.slice(0, i).trim();
  buf = buf.slice(i + 1);
  if (line.startsWith('{')) onTelemetry(JSON.parse(line));
}
```

シリアル通信では、送った 1 行が 1 回で届くとは限りません。途中で切れたり、2 行まとめて届いたりします。**だから「改行が来るまで溜める」処理が要ります。**

## 🔧 改造課題

1. ボタン A の状態も JSON に含めて送る（`{"t":..,"h":..,"btn":1}`）
2. 送信間隔を 100ms にしてみる。ページの表示はどうなるか
3. わざと壊れた JSON を送って、`try/except` が効いていることを確認する

💬 なぜ「1行1JSON」という決まりが必要なのか、説明してみてください。

> 📄 **サンプル解答: `board/answers/ex4_bridge.py`** — 課題1〜3。ボタン C で送信間隔、ボタン B で壊れた JSON を1行送ります。

## つまずいたら

| 症状 | 確認すること |
|---|---|
| ポートが選べない | IDE を切断したか |
| 接続した瞬間にボードが再起動する | ページ側で `setSignals({dataTerminalReady:false, requestToSend:false})` を呼んでいるか |
| 数値が表示されない | IDE のターミナルで `{"t":...}` が流れているか先に確認する |
| ときどき値が飛ぶ | 改行での分割処理が抜けている |

---

# HO-5　AI を組み込む

**所要 60分 ／ ねらい: LLM の出力を機械が使える形に固定する**

> **完成形は `docs/fig8_ho5_complete.svg` です。** HO-4 の図と並べて見てください。**変わるのは真ん中の1ブロックだけ**だと分かります。

## やること

センサーの値を **端末内の AI（Gemini Nano）** に渡し、判断結果を JSON で受け取ってサーボと画面に反映します。

## 手順

### 1. スキーマを決める

**先に「AI に何を返させるか」を決めます。**

```js
const schema = {
  type: 'object',
  properties: {
    servo:  { type: 'integer', minimum: 0, maximum: 180 },
    msg:    { type: 'string', maxLength: 24 },
    reason: { type: 'string', maxLength: 60 }
  },
  required: ['servo', 'msg'],
  additionalProperties: false
};
```

`minimum: 0, maximum: 180` に注目してください。**サーボの物理的な可動範囲を、そのまま AI の出力制約として書いています。** これが今日いちばん覚えて帰ってほしい実装パターンです。

### 2. セッションを作る

```js
const SYSTEM = `あなたは室内環境アドバイザーです。
温度と湿度から換気の必要度を判断し、
必要度を 0（不要）〜180（至急）の整数 servo で表し、
24文字以内の日本語コメントを msg に入れてください。`;

let base;
async function initAI() {
  if (!('LanguageModel' in self)) throw new Error('Prompt API 非対応');
  const a = await LanguageModel.availability();
  if (a === 'unavailable') throw new Error('この端末では利用できません');

  base = await LanguageModel.create({
    initialPrompts: [{ role: 'system', content: SYSTEM }],
    temperature: 0.2,     // 低いほど毎回同じ答えになる
    topK: 3,
    monitor(m) {
      m.addEventListener('downloadprogress', e =>
        console.log(`${Math.round(e.loaded * 100)}%`));
    }
  });
}
```

### 3. 推論する

```js
async function decide(t, h) {
  const s = await base.clone();   // 毎回コピーを作って使い捨てる
  try {
    const out = await s.prompt(`温度 ${t}℃ 湿度 ${h}%`,
                               { responseConstraint: schema });
    return JSON.parse(out);
  } finally {
    s.destroy();
  }
}
```

**✅ 確認**
- [ ] センサー値が変わると AI のコメントが更新される
- [ ] サーボが AI の返した角度に動く
- [ ] **機内モードにしても動く**

3つ目を必ず試してください。**これがオンデバイス AI です。**

## 押さえておくこと

### なぜ `responseConstraint` を使うのか

一度、制約なしで試してみてください。

```js
const out = await s.prompt(`温度 ${t}℃ 湿度 ${h}%`);   // 制約なし
console.log(out);
```

AI は「はい、承知しました。換気の必要度は…」のような文章を返してきます。これを `JSON.parse()` すると例外になり、アプリが止まります。運良く JSON が返っても、`servo: 250` のような範囲外の値が混ざればサーボが唸ります。

**`responseConstraint` は「AI の出力を、機械が受け取れる形に強制する」機能です。** ハードウェアを動かすときは必須と考えてください。

### なぜ毎回 `clone()` するのか

Gemini Nano が覚えていられる文脈は、クラウドの大規模モデルよりずっと短いです。センサー値を毎秒投げ続けると、すぐに溢れてエラーになります。

`clone()` は「システムプロンプトだけ設定済みの、まっさらなセッション」を作ります。使い終わったら `destroy()` で捨てます。

### AI を呼ぶ頻度を落とす

推論は端末の CPU / GPU を使います。**毎秒呼ぶと PC が熱くなり、動作が重くなります。**

```js
// 悪い例: 毎秒
setInterval(() => decide(t, h), 1000);

// 良い例: 状態が変わったときだけ
if (Math.abs(h - lastH) > 5) {
  decide(t, h);
  lastH = h;
}
```

**「いつ AI を呼ぶか」を設計するのは、実務でそのまま使う判断です。** 今日いちばん実務的な学びかもしれません。

## 🔧 改造課題

1. **システムプロンプトを書き換えて、まったく別の役割にする**
   - ペットの見守り／植物の水やり判定／勉強部屋の集中度アドバイザー など
   - コードは1行も変えずに、挙動だけが変わることを体験してください
2. `temperature` を `0.2` → `1.0` にして、答えのばらつきを見る
3. スキーマに項目を1つ足す（例: `emoji`）
4. 制約なしで実行して、何が返ってくるか観察する

💬 このアプリを「クラウドの AI」で作った場合、何が変わるか説明してみてください。

> 📄 **サンプル解答: `board/answers/ex5_ai_samples.md`** — 課題1〜4。HO-5 の課題は**ボード側のコードを1行も変えません。**貼り付け用のシステムプロンプト3種とスキーマ例が入っています。

## つまずいたら

| 症状 | 確認すること |
|---|---|
| `LanguageModel is not defined` | Chrome のバージョン。`file://` で開いていないか |
| `unavailable` が返る | 端末要件を満たしていない。運営に連絡 |
| JSON パースに失敗する | `responseConstraint` を渡しているか |
| 数回動いたあとエラー | `clone()` していない（文脈が溢れている） |
| 応答が遅い | プロンプトを短くする、`topK` を下げる、呼ぶ頻度を下げる |

---

# HO-6　多軸を制御する（Pan-Tilt）

**所要 60分 ／ 3日版のみ ／ 実機は全体で1台（順番に使います）**

## ねらい

HO-3 では GPIO から自分でパルスを作りました。ここでは **専用 IC（PCA9685）に任せる** 方法を学び、使い分けを考えます。

## 前半（全体・実機をプロジェクタに投影）

### 論点1: 同じことを、別の担当者にやらせている

| | HO-3（生 PWM） | HO-6（PCA9685） |
|---|---|---|
| 制御方法 | `duty_ns()` でパルス幅を直接指定 | レジスタに 4096 分割のカウントを書く |
| 軸数 | GPIO 1本につき 1軸 | I2C 2本で最大 16軸 |
| タイミング生成 | ESP32 の CPU | 専用 IC（CPU は空く） |
| サーボ電源 | 自分で外部化する | 基板上で分離済み |

**やっていることは同じで、担当者が CPU から専用 IC に移っただけです。** 1軸なら生 PWM のほうが部品も概念も少なくて済みます。**規模で使い分ける**のが答えです。

### 論点2: I2C アドレスがぶつかる

実演を見てください。

1. ENV Ⅲ だけを繋いで `i2c.scan()` → `0x44` と `0x70`
2. Pan-Tilt も繋いで `i2c.scan()` → `0x40` が増える
3. **この状態で `0x70` を読むと、気圧の値が壊れる**
4. ALLCALL を無効化すると直る

```python
# PCA9685 は初期状態で「All Call」アドレス 0x70 にも応答する。
# ENV Ⅲ の気圧センサー（QMP6988）と同じ番地なので衝突する。
i2c.writeto_mem(0x40, 0x00, b'\x00')   # MODE1 の bit0 を落とす
```

**同じバスに同じ住所の家が2軒あると、郵便が届きません。** データシートを読む理由がここにあります。

### 論点3: 可動範囲を超えると壊れます

ブラケットの構造上、パン・チルトとも 180° 全域は回りません。範囲外の指令を出し続けると、サーボが唸り続けてギヤが傷みます。

**必ずソフトウェアでリミットをかけてください。**

```python
PAN_LIMIT  = (30, 150)     # 実機で確認した値に置き換える
TILT_LIMIT = (70, 130)
```

## 後半（チームごとに順番に）

### ドライバーコード

```python
from machine import I2C, Pin
import time

i2c = I2C(0, scl=Pin(33), sda=Pin(32), freq=100000)   # Core2 PORT.A

class PCA9685:
    def __init__(self, i2c, addr=0x40):
        self.i2c, self.addr = i2c, addr
        # MODE1 に 0x00 を書く = SLEEP 解除 かつ ALLCALL 無効化
        self._w(0x00, 0x00)
        time.sleep_ms(10)

    def _w(self, reg, val):
        self.i2c.writeto_mem(self.addr, reg, bytes([val]))

    def _r(self, reg):
        return self.i2c.readfrom_mem(self.addr, reg, 1)[0]

    def set_freq(self, hz=50):
        prescale = int(round(25000000.0 / (4096 * hz))) - 1   # 50Hz → 121
        old = self._r(0x00)
        self._w(0x00, (old & 0x7F) | 0x10)    # SLEEP に入れないと変更できない
        self._w(0xFE, prescale)
        self._w(0x00, old)
        time.sleep_ms(5)
        self._w(0x00, 0xA0)                   # RESTART + オートインクリメント

    def set_us(self, ch, us):
        count = int(us * 4096 / 20000)        # 20ms 周期を 4096 分割
        count = max(0, min(4095, count))
        self.i2c.writeto_mem(self.addr, 0x06 + 4 * ch,
                             bytes([0, 0, count & 0xFF, count >> 8]))

PULSE_MIN_US, PULSE_MAX_US = 600, 2400        # 実機で校正する
PAN_CH, TILT_CH = 0, 1
PAN_LIMIT, TILT_LIMIT = (30, 150), (70, 130)

pca = PCA9685(i2c)
pca.set_freq(50)

def move(ch, deg, limit):
    deg = max(limit[0], min(limit[1], deg))
    us = PULSE_MIN_US + (PULSE_MAX_US - PULSE_MIN_US) * deg / 180
    pca.set_us(ch, us)

move(PAN_CH, 90, PAN_LIMIT)
move(TILT_CH, 100, TILT_LIMIT)
```

**⚠️ `set_freq(50)` を必ず呼んでください。** 初期状態の PWM 周期は 50Hz ではありません。呼び忘れるとサーボが正しく動きません。

**✅ 確認**
- [ ] `i2c.scan()` に `0x40` が出る
- [ ] パンが左右に動く
- [ ] チルトが上下に動く
- [ ] 唸り音がしない（したらすぐ止めてリミットを見直す）

### 課題: 円を描く

パンとチルトを協調させて、指し示す先が円を描くようにしてください。

```python
import math
t = 0
while True:
    pan  = 90 + 40 * math.cos(t)
    tilt = 100 + 20 * math.sin(t)
    move(PAN_CH,  pan,  PAN_LIMIT)
    move(TILT_CH, tilt, TILT_LIMIT)
    t += 0.1
    time.sleep_ms(50)
```

**✅ 確認**
- [ ] 指し示す先が滑らかな円を描く

## 🔧 改造課題

1. HO-5 のスキーマを `{pan, tilt, msg}` に変えて、AI に方向を決めさせる
2. 8 の字を描く
3. `set_freq()` の引数を 60 や 100 に変えると何が起きるか観察する（**すぐ 50 に戻すこと**）

💬 1軸だけ動かしたいとき、PCA9685 と生 PWM のどちらを選ぶか、理由とともに説明してみてください。

---

# 発展課題　カメラを使う（任意）

**中間レビューを通過したチームのみ着手してください。**

Prompt API はテキストだけでなく **画像入力** にも対応しています。

**⚠️ Pan-Tilt に付属しているカメラは Raspberry Pi 用で、Core2 では使えません。** 代わりに **PC の内蔵 Web カメラ** を使います。

```js
const session = await LanguageModel.create({
  expectedInputs: [{ type: 'image' }]
});

const result = await session.prompt([
  { role: 'user', content: [
      { type: 'image', value: imageBlob },
      { type: 'text',  value: 'この画像に人はいますか。JSONで答えて' }
  ]}
], { responseConstraint: visionSchema });
```

この構成には大きな意味があります。**カメラ映像が一切ネットワークに出ません。** 「なぜクラウドではなく端末内の AI なのか」に対する、最も強い答えになります。

---

# 付録A　チートシート

## ピン配置（M5Stack Core2 for AWS）

| ポート | 場所 | ピン | 用途 |
|---|---|---|---|
| PORT.A | 本体上部・赤 | **G32 (SDA) / G33 (SCL)** | I2C（ENV Ⅲ、Pan-Tilt） |
| PORT.B | 本体上面の左・黒 | **G26** / G36（入力専用） | サーボの PWM 信号 |
| PORT.C | 本体上面の右・青 | 黄=G14 / 白=G13 | 予備 |
| LED バー | 本体の左右の側面 | **G25** | SK6812 × 10（左5＋右5／明るさ 60 以下） |

**GPIO16 / GPIO17 は使えません**（PSRAM が使用中）。

## I2C アドレス

| デバイス | アドレス |
|---|---|
| SHT30（温湿度・ENV Ⅲ） | 0x44 |
| QMP6988（気圧・ENV Ⅲ） | 0x70 |
| PCA9685（Pan-Tilt 制御基板） | 0x40 |
| PCA9685 の All Call | 0x70 ← **無効化すること** |

## 配線色

| サーボ（SG90） | 意味 |
|---|---|
| 橙 | 信号 |
| 赤 | 電源 |
| 茶 | GND |

| Grove ケーブル | 意味 |
|---|---|
| 黄 | SDA / 信号線 |
| 白 | SCL |
| 赤 | 5V ← **使わない** |
| 黒 | GND |

## サーボのパルス幅

```
周期 20 ms（50 Hz）

0.5 ms →   0°
1.45ms →  90°
2.4 ms → 180°

※ 個体差あり。実機で校正すること
```

## JSON プロトコル

```
ボード → PC:  {"t":25.3,"h":48.1,"btn":0}
PC → ボード:  {"servo":120,"msg":"換気推奨"}
```

## よく使うコード片

```python
# I2C 初期化（Core2 PORT.A）
i2c = I2C(0, scl=Pin(33), sda=Pin(32), freq=100000)

# バススキャン
print([hex(a) for a in i2c.scan()])

# サーボ（生 PWM）
servo = PWM(Pin(26), freq=50)
servo.duty_ns(int(us * 1000))

# LED バー（UIFlow2）
from hardware import RGB
rgb25 = RGB(io=25, n=10, type="SK6812")
rgb25.set_brightness(12)     # 0〜100 のパーセント
rgb25.fill_color(0x33ff33)
rgb25.set_color(0, 0x0078ff)
```

## 画面（UIFlow2 / LVGL）

```python
page0 = m5ui.M5Page(bg_c=0x000000)
lbl = m5ui.M5Label("文字", x=20, y=60,
                   text_c=0xffffff, bg_c=0x000000, bg_opa=0,
                   font=lv.AlibabaSans_JP24, parent=page0)
page0.screen_load()          # ★これを忘れると何も表示されない★

lbl.set_text(str('新しい文字'))
lbl.set_text_color(0xff3300, 255, 0)
page0.set_bg_color(0x3333ff, 255, 0)
```

| フォント | 用途 |
|---|---|
| `lv.AlibabaSans_JP24` | **日本語が出せる。これ1種類のみ（サイズ24固定）** |
| `lv.font_montserrat_*` | 欧文のみ。日本語は □ になる。**サイズは複数選べる** |

日本語を使う場合はサイズ 24 固定で、**1画面に 8 行ほど入ります**。それ以上に情報を詰めたいときは、英語表記に切り替えて小さいフォントを使う手があります。日本語にこだわる必要はありません。

```js
// Prompt API
const a = await LanguageModel.availability();
const s = await LanguageModel.create({ initialPrompts: [...] });
const out = await s.prompt(text, { responseConstraint: schema });

// Web Serial
const port = await navigator.serial.requestPort();   // クリックから呼ぶこと
await port.open({ baudRate: 115200 });
```

---

# 付録B　エラー辞典

## ボード側

| エラー / 症状 | 原因と対処 |
|---|---|
| `OSError: [Errno 19] ENODEV` | I2C にデバイスがいない。`scan()` で確認。PORT.A に挿さっているか |
| `OSError: [Errno 110] ETIMEDOUT` | I2C の応答なし。ケーブルの接触、アドレス違い |
| `AttributeError: 'module' object has no attribute ...` | UIFlow2 の API 名違い。ブロック生成コードを見て合わせる |
| `MemoryError` | ループ内で大きなオブジェクトを作り続けている |
| 起動直後に再起動を繰り返す | `main.py` の無限ループでエラー。IDE から `main.py` を消す |
| Brownout detector was triggered | 電源不足。サーボの配線を確認 |

## ブラウザー側

| エラー / 症状 | 原因と対処 |
|---|---|
| `LanguageModel is not defined` | Chrome が古い、または `file://` で開いている |
| `NotFoundError: No port selected` | ポート選択をキャンセルした |
| `InvalidStateError: The port is already open` | すでに接続済み。一度切断する |
| `Failed to open serial port` | IDE が掴んでいる。IDE を Disconnect する |
| `SecurityError` | `https` でも `localhost` でもないページで API を呼んでいる |
| `must be handling a user gesture` | `requestPort()` をクリック以外から呼んでいる |
| `JSON.parse` の SyntaxError | `responseConstraint` を渡していない／改行分割の処理漏れ |

---

# 付録C　運営用・実機検証チェックリスト

**このハンズオンを実施する前に、運営が実機で確認する項目です。**

## 事前検証（T-3週）

### ボードと環境

- [ ] Chrome のバージョンが 148 以上（公式ビルド）
- [ ] `LanguageModel.availability()` が `available` を返す
- [ ] 機内モードでも推論が動く
- [ ] UIFlow2 Web IDE で Core2 が認識される
- [ ] ViperIDE でも認識される（並行選択肢として案内する場合）
- [ ] 本体側面の LED バー（SK6812 × 10）が G25 で光る

### HO-1

- [x] LED バー（G25 / 10個）が `from hardware import RGB` で光る **（確認済）**
- [x] `set_brightness()` は 0〜100 のパーセント。12% で十分 **（確認済）**
- [ ] `set_color(番号, 色)` で 1 個ずつ指定できるか
- [ ] 白 100% で 10 個点灯したときの挙動（説明用に一度だけ）
- [ ] **白 `0xffffff` × 10個で明るさを上げ、発熱・リセットの有無を確認**
- [ ] 安全に使える明るさの上限値を決め、教材の既定値を確定する
- [ ] バーグラフ表示が意図どおり動く
- [ ] `M5.BtnA.isPressed()` が動く

### HO-2

- [ ] `i2c.scan()` の実際の出力を控える（`0x44` `0x70` 以外に何が出るか）
- [ ] 温湿度の値が妥当（室温・室湿と大きくずれていないか）
- [ ] 息を吹きかけて湿度が上がる

### HO-3

- [x] 画面は LVGL。`M5Label` / `set_text()` / `screen_load()` **（確認済）**
- [x] 日本語フォントは `lv.AlibabaSans_JP24` のみ。サイズ24固定 **（確認済）**
- [ ] `set_text_color(色, 255, 0)` が動く
- [x] 日本語24pt で 1画面に約8行 **（確認済）**
- [ ] ブレッドボードで 10 分間の連続動作に耐える
- [ ] `duty_ns()` が使える（`duty()` しかない古い版でないか）
- [ ] **サーボ個体の `PULSE_MIN_US` / `PULSE_MAX_US` の実測値を控える**
- [ ] **わざと Grove 給電にして再起動する様子を動画撮影**（教材用）
- [ ] GND を外したときの「暴れる」挙動を確認（説明の裏取り）

### HO-4

- [ ] `main.py` 自動実行 → IDE 切断 → ページ接続の流れが通る
- [ ] `setSignals` なしで接続するとリセットがかかるか確認（Core2 は USB-UART ブリッジ経由のため要検証）
- [ ] 1 秒間隔の送信でページが安定して更新される
- [ ] 100ms 間隔にしたときの挙動を確認（改造課題の答え合わせ）

### HO-5

- [ ] `responseConstraint` が期待どおり効く
- [ ] **制約なしで実行したときに何が返るかを控える**（説明の実例に使う）
- [ ] `clone()` なしで連続実行すると何回目でエラーになるか
- [ ] 推論 1 回あたりの体感時間を計測

### HO-6（Pan-Tilt）

- [ ] **SDA / SCL のアイドル電圧をテスターで実測** → 5V ならレベルシフターを挿入
- [ ] `i2c.scan()` に `0x40` が出る（基板のアドレス設定を確認）
- [ ] **ALLCALL 未無効化のとき、`0x70` の読み値が実際に壊れることを確認**
- [ ] **パン・チルトの可動範囲を実測**し `PAN_LIMIT` / `TILT_LIMIT` を確定
- [ ] `PULSE_MIN_US` / `PULSE_MAX_US` を実測
- [ ] 2 軸同時動作で電圧降下が起きないか（コンデンサー追加の要否）
- [ ] サーボの発熱を 10 分連続動作で確認（定格 3.6〜4.8V に対し 5V 供給の場合）
- [ ] 円を描くコードが滑らかに動く

## 確定させる数値（記入欄）

| 項目 | 実測値 |
|---|---|
| SG90 `PULSE_MIN_US` | |
| SG90 `PULSE_MAX_US` | |
| Pan-Tilt `PULSE_MIN_US` | |
| Pan-Tilt `PULSE_MAX_US` | |
| `PAN_LIMIT` | |
| `TILT_LIMIT` | |
| PCA9685 の I2C アドレス | |
| I2C バスのアイドル電圧 | |
| `i2c.scan()` の実出力 | |
| UIFlow2 の画面 API 名 | |

**この表を埋めてから手順書を印刷してください。** 空欄のまま配ると、参加者が自分で探すことになり時間を取られます。

---

*この手順書は実機検証前の版です。付録C の数値を確定させたうえで、本文中の該当箇所を更新してから配布してください。*
