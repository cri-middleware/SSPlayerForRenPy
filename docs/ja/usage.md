# ▶️ 再生と制御 (Usage Guide)

このガイドでは、シーンにアニメを表示するところから、立ち絵、喋るキャラ、スクリーン、エフェクト、イベントコールバックまでを順に説明します。

> [!NOTE]
> パーツ、セルマップ、アニメーションパック、ラベルといった SpriteStudio の用語は、SpriteStudio Docs ポータルの [用語集](https://cri-middleware.github.io/SpriteStudio-Docs/ja/sdk/glossary/#-制作---spritestudio-側) で説明しています。

---

## 1. シーンに表示する (`show`)
変換したパックは、Ren'Py が `images/` の下のファイルを画像にするのと同じように、最初から画像になっています。`ss_assets/Ringo/Ringo.ssab` は `show ringo` で表示でき、そのアニメーションはそれぞれ属性として `show ringo wait1` のように指定できます。インタラクティブディレクター（開発者モードで **D**）にもこれらの画像とアニメーションが並び、そこで別のアニメーションを選ぶと表示中のものと入れ替わります。

```renpy
label start:
    show ringo wait1
```

> [!TIP]
> どのパック／アニメーションを使えばいいか分からないときは、開発者モードで **Shift+B** から **SpriteStudio Browser** を開けば、全 `.ssab` を一覧・ライブプレビューし、貼り付け可能なスニペットをコピーできます。詳細は下の **SpriteStudio Browser**（§10）を参照。

### 立ち絵として使う (image 宣言と Character 連携)
Ren'Pyの `image` ステートメントと組み合わせることで、ノベルゲームにおける**キャラクターの立ち絵**として強力に機能します。`aliases` 引数を使うと、Ren'Pyのアトリビュート名とSpriteStudio内のモーション名を紐付けることができます。

```renpy
# キャラクターの定義（.ssab パスを指定）
image ringo = SSPlayer(
    "ss_assets/Ringo/Ringo.ssab",
    aliases={
        "idle": "wait1",    # 'idle' が呼ばれたら 'wait1' モーションを再生
        "happy": "joy",
        "walk": "walk",
        "attack": ["attack1", "wait1"] # リストを渡すと順番に連続再生！
    }
)

define r = Character("Ringo", image="ringo")

label start:
    # デフォルトの立ち絵を下端中央に表示（idleモーション）
    show ringo idle

    r happy "アトリビュートを変えるだけでモーションが切り替わるよ！"

    # Transform (移動) と組み合わせて歩かせる
    show ringo walk at left
    with move

    r attack "攻撃！ (attack1 が終わると自動的に wait1 に戻ります)"
```

属性を複数並べると、`aliases` のリストと同じように順番に再生します。`show ringo attack1 wait1` は attack1 を 1 回再生してから、プレイヤーの `loop` に従って wait1 を再生します。`still` を付けると止まります。`show ringo dead still` は dead を 1 回再生して最後の絵で止まり、`show ringo still` は画像が最初に再生するアニメーションの最初の絵で止まります。パックに `still` という名前のアニメーションやエイリアスがあるときは、そちらを再生します。インタラクティブディレクターでは、`still` は表示中のアニメーションを差し替えずにオン・オフできます。

> [!NOTE]
> **属性は `SSPlayer` の画像に持たせ、拡大縮小や配置は表示するときに指定してください。** ATL ブロックや `At()` でプレイヤーを包んで定義した画像は Transform で、Transform は属性を受け付けません（このプレイヤーではなく Ren'Py の決まりです）。そのため、そうした画像に `show ringo happy` と書くと、開発者モードではエラーになり、リリースでは無視されます。変形は `show ringo happy at half` のように表示のほうに付けるか、Ren'Py の `config.tag_transform` で、`at` の無いそのタグの表示すべてに付けてください。
>
> ```renpy
> transform half:
>     zoom 0.5
>
> init python:
>     config.tag_transform["ringo"] = half
> ```

### もっと簡単に：喋るキャラ (`SSCharacter`)
`SSCharacter` を使うと、**台詞を喋っている間は talk、止まれば idle に自動で切り替わる**“生きたキャラ”を1行で定義できます。`image` 宣言と `Character` の準備、しゃべりへの同期がまとめて行われ、行ごとの Python は不要です。

```renpy
# 画像登録 + Character + 口パク連動をまとめて定義（タグは .ssab の stem = "ringo"）
define ringo = SSCharacter(
    "ss_assets/Ringo/Ringo.ssab",
    talk="joy",      # 喋っている間に再生するアニメ名（Ringo には talk が無いので joy）
    idle="wait1",    # 無音時のアニメ名
)

label start:
    show ringo            # タグ "ringo" で表示
    ringo "やあ。喋っている間は talk、終わると idle に戻るよ。"
```

- 画像タグは `.ssab` のファイル名 stem を小文字化したもの（例 `"ringo"`）。`tag=` で上書き可。
- `aliases=`（感情など）や `size=`（[サイズと配置](#サイズと配置) を参照）も渡せます。
- 既定では、台詞が表示されたとき（`show_done`）に talk を始め、台詞を閉じるとき（`end`）まで続けます。文字の表示が終わったところで止めたいときは `stop=("slow_done", "end")` を渡します。`start` / `stop` には Character のコールバックイベント名を渡します。

> [!NOTE]
> 台詞の間は `talk` が表示中の属性を置き換えるため、`show ringo happy` のような感情は台詞の間は見えませんが、台詞が終わると元に戻ります。感情ごとの talk アニメには対応していません。

### 画像の名前
変換したパックが `show` で使う画像になるときの決まりです。

- タグはファイル名を小文字にしたもので、`show` に書けない文字（空白や括弧）は `_` に置き換わります。`BG art w pink.ssab` なら `bg_art_w_pink` です。対象のパックはSpriteStudio Browserに並ぶもの（`ss_assets/` と Auto Importer の `ss_output_dir` の下）です。
- ゲームがすでに定義しているタグ（`image` 文、`SSCharacter`、`images/` の下のファイル）には手を付けないので、上の定義を書けばそちらが使われます。同じタグになるパックが 2 つあるときは、パス順で先のものがそのタグになります。
- `define ss_auto_images = False` で、パックが自動で画像になるのを止められます。

---

## 2. スクリーンに置く (`SSPlayer`)
スクリーンでは `SSPlayer` を `add` します。上の画像の中身と同じものです。

```renpy
screen demo():
    # 第1引数は .ssab のパス（game/ からの相対パス）
    add SSPlayer("ss_assets/Ringo/Ringo.ssab") xalign 0.5 yalign 0.5
```

スクリーンは操作のたびに評価し直されますが、引数が同じあいだは表示中のプレイヤーをそのまま使い続けるので、アニメは台詞をまたいで再生を続けます。引数を変えると（スクリーン変数で `animation=` を切り替えるなど）、新しいプレイヤーになり、先頭から再生されます。

変数に入れたプレイヤーは、画面に出ているものそのものです。`default ringo = SSPlayer(...)` のあと、スクリーンの `add ringo` も `show expression ringo` もそのプレイヤーを表示するので、`ringo.ss_*` の呼び出し（オーバーライド、アタッチ、`ss_set_animation()` など）は描かれているものにそのまま届きます。同じプレイヤーを複数の場所に同時に置くと（2 つのタグや、`SnowBlossom` のパーティクルなど）、どこでも同じフレームを描きます。

### 基本パラメータ
- **第1引数**: 再生する `.ssab` のパス（`game/` からの相対、例 `"ss_assets/Ringo/Ringo.ssab"`）。`.ssab` とそのテクスチャ・外部インスタンスパックは同居しているので、これだけで関連リソースも解決されます。**`.rpa` アーカイブ内の `.ssab` も読み込めます**（Ren'Py のローダ経由）。
- **`animation` (省略可能)**: 初期状態で再生するアニメーション名。省略時はデータ内の最初のアニメーションが再生されます。**存在しない名前を渡すと初回表示時にエラー**（有効なアニメーション名の一覧つき）になります。`image` や `define` に書いたプレイヤーなら、それより前に lint（`renpy.sh . lint`、ランチャーの **スクリプトチェック(Lint)**）が報告します。読み込めない `.ssab` のパスや、どのアニメにも当たらない画像属性も同じです。
- **`loop` (省略可能)**: 再生回数。`-1`（既定）で無限ループ、`1` で1回再生、`N` でN回再生。`0` は `-1`（無限）の別名で、「再生しない」ではありません。
- **`speed` (省略可能)**: 再生速度の倍率（既定 `1.0`）。
- **`size` (省略可能)**: キャンバスの代わりに使う `(w, h)` の箱（正方形なら数値1つ）。アニメの原点は箱の中央に置かれます。ふつうは不要です（下記参照）。

### サイズと配置
`size` を省くと、プレイヤーの大きさは SpriteStudio で**そのアニメを作ったキャンバス**になり、アニメの原点はキャンバスの基準点（pivot）の位置に置かれます。そのアニメを PNG で書き出したときと同じ枠です。そのため普通の画像と同じように配置でき、`xalign` / `xpos`、`at left` / `at right`、Ren'Py 既定の下端中央への配置がそのまま効きます。キャンバスの下端に立つように作ったキャラクターは、`ypos` で指定した位置に立ちます。

- 大きさはプレイヤーが**最初に**再生するアニメで決まり、あとでアニメを切り替えても変わりません（`ss_set_animation()` でも、`show ringo dead` のような画像属性でも同じ）。そのため、より広いキャンバスで作られたアニメに切り替えてもスプライトは動きません。枠の外にはみ出した部分もそのまま描画されます。
- 自分で決めた箱に収めるときは、Ren'Py の `fit` 変換プロパティを使います。`scale-down` は大きすぎるキャンバスだけを縮め、小さいものはそのままにします。

```renpy
add SSPlayer("ss_assets/Ringo/Ringo.ssab") fit "scale-down" xysize (400, 300) xalign 0.5 yalign 1.0
```

---

## 3. エフェクトとしての利用 (ループ回数の制御)
魔法の爆発やヒットエフェクトなど、一度だけ再生して終わるアニメーションの場合は、`loop` 引数で再生回数を制限できます。

```renpy
image hit_effect = SSPlayer(
    "ss_assets/ParticleEffect/e038.ssab",
    animation="hit",
    loop=1 # 1 回再生したら最後のフレームで止まる（画像は hide するまで表示されたまま）
)

label battle:
    # 攻撃に合わせて指定位置にエフェクトを表示。このエフェクトは
    # キャンバスの中央を原点に作られているので、xcenter / ycenter で置ける
    show hit_effect:
        xcenter 490 ycenter 410
    "ドガァン！"
```

---

## 4. Pythonコードからの動的制御
ゲーム中の処理に応じてPython（スクリプト）から直接アニメーションを切り替えたり、情報を取得したりすることも可能です。

```renpy
$ player = SSPlayer("ss_assets/Ringo/Ringo.ssab")

# 収録されているすべてのアニメーション名リストを取得
$ anim_names = player.ss_animation_names()

# 現在再生中のアニメーション名を取得
$ current_anim = player.ss_get_current_animation()

# 任意のアニメーションへの切り替え（切り替え＋頭出し → 再生）
$ player.ss_play("run")
```

- **切り替えと再生の分離**: `ss_set_animation("run")` はアニメーションを切り替えてポーズ（頭出し）するだけで、再生は開始しません。`ss_play()` で再生を開始します。
- **切り替えは軽い処理です**: テクスチャなど `.ssab` に必要なリソースは初回表示時にまとめて読み込まれるので、`ss_set_animation()` は毎フレーム呼んでも問題ない軽さです（アニメーション単位の読み込みは発生しません）。
- **再生制御**: `ss_pause()` / `ss_resume()` / `ss_stop()`（再生ヘッドは **その場に留まり**、`ss_stop()` では巻き戻りません。先頭に戻すのは `ss_play()` です）、フレーム操作 `ss_set_frame_no()` / `ss_get_frame_no()`、速度 `ss_set_speed_scale()`、ループ `ss_set_loop_count()` などが利用できます。ループ回数は速度と同じくプレイヤーの設定で、`ss_set_animation()` で切り替えても残り、切り替え先のアニメーションもその回数だけ再生されます（設定するまではコンストラクタの `loop` です）。例外は待っているシーケンスで、切り替えるとシーケンスは破棄され、回数はコンストラクタの `loop` に戻ります。
- **再生区間**: `ss_set_animation_section(start, end)` は、現在のアニメーションの `start` から `end` までのフレームだけを再生します。両端を含むので、両端が同じフレームの区間はその 1 フレームを再生します（最後のフレームでも同じです）。アニメーションの範囲外の値（`-1` など）を渡すと、その側はアニメーションの端になります。両端が範囲内で終わりが始まりより前なら受け付けず、`False` を返し、区間と再生ヘッドはそのままにします。区間は `ss_start_frame()` / `ss_end_frame()` で読み戻せます。区間は現在のアニメーションのもので、次の `ss_set_animation()`、シーケンスが次へ進んだとき、トラック 0 のクロスフェードからは、新しいアニメーション全体を再生します。セーブをロードすると区間も戻ります。
- **ラベルで指定する再生区間**: `ss_set_animation_section_by_label(start_label, end_label, start_offset=0, end_offset=0)` は、同じ区間の両端を現在のアニメーションの[ラベル](https://cri-middleware.github.io/SpriteStudio-Docs/ja/sdk/glossary/#-制作---spritestudio-側)で指定します。`start_label` のフレームに `start_offset` を足したところから、`end_label` のフレームに `end_offset` を足したところまでで、インスタンスパーツの開始・終了ラベルと同じ規則です。`"_start"` と `"_end"` は、同じ名前のラベルが無ければアニメーションの最初と最後のフレームです。アニメーションに無いラベルを渡したときも `False` を返し、区間と再生ヘッドはそのままにします。`ss_label_table()` は現在のアニメーションのラベルをフレーム順に返します（`ss_label_table("walk")` で別のアニメーション）。`.labels` の各要素が `.name` と `.frame` を持ち、`.start_frame` / `.end_frame` はアニメーション自身の範囲です。
- **再生の完了**: `ss_is_finished()` は設定したループをすべて再生し終えたかを返します。パルスではなく **状態** で、完了時にラッチされ、次の `ss_play()` / `ss_set_animation()` まで `True` のままです（見ていなかった完了を後から問えます）。`not ss_is_playing()` とは違います — `ss_stop()` でも再生は止まりますがそれは完了ではなく、その 2 つを区別できるのがこれだけです。ループ回数が無限のときは `True` になりません。立ち上がりエッジは `on_animation_finished` コールバックで、シーケンス指定時はどちらも「シーケンス全体が尽きたこと」を指します（個々のクリップではありません）。
- **再生方向**: `ss_set_playback_direction(direction, style)` は `ssruntime` が公開している 2 つの列挙子 — `DIRECTION_FORWARD` / `DIRECTION_BACKWARD` と `STYLE_NORMAL` / `STYLE_PINGPONG` — を取ります。逆再生は `ss_set_playback_direction(ssruntime.DIRECTION_BACKWARD, ssruntime.STYLE_NORMAL)`、往復再生は `STYLE_PINGPONG` です。生の `0` / `1` ではなくこちらを使ってください。現在の設定は `ss_get_playback_direction()` / `ss_get_playback_style()` で取得できます（往復再生の戻り区間でも、返るのは「設定値」であって進行方向ではありません）。実際の進行方向は `ss_is_playing_forward()` です — **音声はこれでゲートしてください**。逆再生音声は無いため、後ろ向きの脚で跨いだサウンドキーは鳴らすべきものではありません。
- **ループ跨ぎ**: `ss_just_looped()` は直近の update でループ境界を跨いだかどうかを返します。**パルス**であって状態ではないため、跨いだ tick の内側でのみ `True` で、1 tick 遅れて読むと `False` になります。
- **フレームスキップ**: 既定は**オン**で、処理が詰まった直後は先のフレームへ追いついて時間どおりに再生します（2秒のアニメは常に2秒）。`ss_set_frame_skip_enabled(False)` にすると1描画につき1フレームずつ進み、フレームを飛ばさない代わりに引き伸ばされます。1コマも飛ばしたくない短いエフェクトなどで使ってください。コンストラクタの `frame_skip=False` でも指定できます。
- **パーツ照会**: `ss_part_transform("part名")` で直近フレームのパーツのローカル変換（x/y/回転/スケール）を取得できます。パーツ照会 API の全体と、表示物をパーツに追従させる方法は下の **パーツトラッキング**（§5）を参照。

### アニメーションのブレンド（クロスフェードと重ね合わせ） { #mixing-animations }

同じ `.ssab` のアニメーション同士を、パッと切り替える代わりにじわっと移り変わらせたり（クロスフェード）、あるアニメーションの上に別のアニメーションを重ねたり（歩きの上に手振り、何にでも瞬き、など）できます。プレイヤーは **トラック** を積み重ねて持っています。トラック 0 は `ss_set_animation()` で設定したアニメーションで、その上のトラックは、下までで決まったポーズにそれぞれのアニメーションを重ねます。

```renpy
# 今再生しているものから "walk" へ 0.3 秒でフェード
$ ringo.ss_crossfade(0, "walk", 0.3)

# "attack1" を上に重ねて 1 回だけ再生し……
$ ringo.ss_set_track_animation(1, "attack1")
$ ringo.ss_set_track_loop_count(1, 1)

# ……終わったらフェードアウト
if ringo.ss_is_track_finished(1):
    $ ringo.ss_fade_track(1, 0.0, 0.2)
```

- **トラック 0 のクロスフェードは、呼んだ時点で切り替わります。** そこから `ss_get_current_animation()` は入ってくる側の名前を返し、`ss_is_finished()`、`on_animation_finished` / `on_animation_looped`、イベントも入ってくる側のものになります。出ていく側がフェード中に終わっても、プレイヤーは終了になりません。フェード前のアニメーションを `ss_set_animation()` すればそちらに戻れます。フェード先のアニメーションを `ss_set_animation()` しても何も起きず、フェードはそのまま続きます。
- **引き継がれるもの。** 速度・再生方向・フレームスキップ・フレームレートの上書きはトラックの設定なので、入ってくる側も出ていく側と同じように再生されます。ループ回数も、`ss_set_loop_count()` で設定した回数（設定していなければコンストラクタの `loop`）が入ってくる側に掛かります。待っているシーケンスは `ss_set_animation()` と同じく破棄されます。パーツオーバーライドは残ります。`on_animation_started` は呼ばれません（切り替えであって、再生の開始ではないため）。
- **重ね合わせ。** `ss_set_track_animation(track, name)` は、フェードせずにトラックへアニメーションを載せます。`ss_set_track_alpha(track, alpha)` でそのトラックの効き具合を決め、`ss_fade_track(track, alpha, duration)` でそこまでフェードさせます。`ss_set_track_blend(track, ssruntime.TRACK_BLEND_ADDITIVE)` にすると、ポーズに混ぜる代わりに足し込みます。トラックが動かすのは、そのアニメーションにキーがあるアトリビュートだけです。
- **再生設定はトラックごと** にあり（`ss_set_track_speed()`、`ss_set_track_loop_count()`、`ss_set_track_playback_direction()`、`ss_set_track_frame_skip_enabled()`、`ss_set_track_frame_rate()`）、あとからそのトラックに載せるアニメーションにも効きます。トラック 0 の設定はプレイヤー自身の設定（`ss_set_speed_scale()` など）です。ただしループ回数は例外で、トラックに載せたアニメーションは回数を設定するまで無限にループします。回数はアニメーションを載せた後に設定してください。
- **終わったトラックは最後のフレームのまま** 混ざり続けます。フェードさせるか、`ss_clear_track(track)` で空にするまでそのままです。終わったかどうかは `ss_is_track_finished(track)`（トラック 0 の `ss_is_finished()` に当たるもの）、ループの瞬間は `ss_track_just_looped(track)` で分かります。プレイヤーの再生を終わらせるのは、トラック 0 の終了だけです。
- **歩調を揃えて始める。** アニメーションを載せる前に `ss_set_track_sync(track, ssruntime.TRACK_SYNC_START)` にしておくと、トラック 0 と同じ周期の位置から始まります（歩き同士なら歩幅が揃います）。
- **再生制御はスタック全体に効きます。** `ss_pause()` / `ss_resume()` / `ss_stop()` はすべてのトラックとフェードを止め、再開し、停止します。`ss_play()` が頭出しするのはトラック 0 だけです。トラック 0 が終わった後も、他のトラックは動き続けます。
- **`ss_set_animation()` はスタックをトラック 0 だけに戻します。** 重ねていたものは、その後で載せ直してください。またスタックはセーブされません。セーブをロードすると、プレイヤーはトラック 0 のアニメーションのセーブ時のフレームから戻り、他のトラックはありません。
- **1 つのトラックに複数のアニメーション。** `ss_add_track_source(track, name, weight)` はトラックに別のアニメーションを足し、そのハンドルを返します。`ss_set_source_weight(source, weight)` で比率を決めます（歩きから走りへのブレンドなど）。`ss_track_main_source(track)` は、トラックに載せたアニメーションのハンドルです。ランタイムはソースを解放すると（クロスフェードを終えた出ていく側など）ハンドルを使い回すので、ハンドルは持ち続けずに、その都度問い合わせてください。

| 呼び出し | 内容 |
|---|---|
| `ss_crossfade(track, name, duration)` | トラックを別のアニメーションへ、`duration` 秒（0 より大きい値）のフェードで切り替える |
| `ss_set_track_animation(track, name)` | フェードせずにトラックへアニメーションを載せる |
| `ss_clear_track(track)` / `ss_track_count()` | トラックを空にする / トラックの数 |
| `ss_set_track_alpha(track, alpha)` | トラックの効き具合（`0.0`〜`1.0`） |
| `ss_fade_track(track, alpha, duration)` | トラックの alpha を `duration` 秒（0 より大きい値）でフェードさせる |
| `ss_track_fade_progress(track)` / `ss_cancel_track_fade(track)` | 進行中のフェードの進み具合（`0.0`〜`1.0`、フェード中でなければ `None`）/ その位置でフェードを止める |
| `ss_set_track_blend(track, blend)` | `ssruntime.TRACK_BLEND_MIX`（既定）か `TRACK_BLEND_ADDITIVE` |
| `ss_set_track_sync(track, sync)` | `ssruntime.TRACK_SYNC_FREE`（先頭から。既定）か `TRACK_SYNC_START`（トラック 0 に揃える） |
| `ss_set_track_frame(track, frame)` | トラックの再生位置を動かす |
| `ss_is_track_finished(track)` / `ss_track_just_looped(track)` | トラックのアニメーションがループを再生し終えた（状態）/ 直近の update でループした（パルス） |
| `ss_set_track_outgoing_event_threshold(track, threshold)` | クロスフェードの出ていく側にもイベントを出させる（§8 を参照） |
| `ss_add_track_source(track, name, weight)` | トラックに別のアニメーションを足す。ハンドルを返す |
| `ss_set_source_weight(source, weight)` / `ss_set_source_frame(source, frame)` / `ss_set_source_event_threshold(source, threshold)` | ソースごとの weight、再生位置、イベントを出し始める weight |

設定値は対応する `ss_get_*` で読み戻せます（フレームスキップは `ss_is_track_frame_skip_enabled()`）。セッターは断られると `False` を返し（存在しないアニメーション・トラック・ハンドル、0 の `duration` など）、ゲッターは読むものが無いと `None` を返します。

---

## 5. パーツトラッキング（指定パーツへの追従）

指定したパーツに、ユーザーが用意した表示物（武器・エフェクト・当たり判定の目印など）を毎フレーム追従させる機能です。子はそのパーツの位置で**プレイヤー自身の描画結果に合成**されます。子とその中身はユーザーが所有し、プレイヤーはそれを描画するだけです。またプレイヤーの描画に内包されるので、プレイヤーに掛けた `at` 節・`Transform`・`zoom` はそのまま子にも及びます。

> 子には任意の Ren'Py 表示物を指定できます。画像名でも `"file.png"` でも `Text(...)`・`Solid(...)`・`Transform(...)` でも、別の `SSPlayer` でも構いません。

コンストラクタの `attachments=` に `{パーツ名: 子}` の辞書を渡して設定します。

```renpy
image ringo = SSPlayer(
    "ss_assets/Ringo/Ringo.ssab",
    attachments={"head": Text("！", size=40), "hand_r": "sword.png"},
)
```

| 設定 | 説明 |
|---|---|
| **part** | 追従対象のパーツ名（SpriteStudio でのパーツ名）。`ss_part_names()` で一覧でき、SpriteStudio Browser (Shift+B) でもパックごとに確認できます |
| **child** | 追従させる表示物 |
| **anchor** | 子のどの点をパーツに合わせるか。子のサイズに対する 0〜1 の割合で指定します。`(0.5, 0.5)` で中心（既定）、`(0.5, 1.0)` なら下端がパーツ位置に来ます（持ち物の握り）。回転・拡縮の基準点も兼ねます |
| **angle** | パーツ自身の回転に加算する固定の回転オフセット（度、時計回りが正）。子の基準の向きをパーツのローカル軸に合わせるために使います |
| **drive_position** | パーツの位置を反映するか。既定 ON |
| **drive_rotation** | パーツの回転を反映するか。既定 ON |
| **drive_scale** | パーツの拡縮も反映するか。**既定 OFF** — 追従対象はパーツの位置に置くもので、パーツに大きさを決めさせるものではありません |
| **on_hide** | パーツが hide のフレームでの挙動。`"follow"`（描画を継続。既定）/ `"hide"`（そのフレームは子を消す） |

### スクリプトからの登録

コンストラクタを使わず、実行時に追加・解除することもできます。

```renpy
# 剣を下端（握り）で持たせ、指の向きに沿わせる
$ sword = ringo.ss_attach("hand_r", "sword.png", anchor=(0.5, 1.0), angle=-90)

# パーツの拡縮も反映し、hide のフレームでは描画しない
$ ringo.ss_attach("head", "aura.png", drive_scale=True, on_hide="hide")

# 解除（子を指定 / パーツを指定 / 全解除）
$ ringo.ss_detach(child=sword)
$ ringo.ss_detach(part="hand_r")
$ ringo.ss_clear_attachments()
```

| メソッド | 説明 |
|---|---|
| `ss_attach(part, child, drive_scale, on_hide, anchor, angle, drive_position, drive_rotation)` | 追従を追加し、正規化された子を返す（`ss_detach` にそのまま渡せます） |
| `ss_detach(child=None, part=None)` | その子 / そのパーツに一致する追従をすべて削除し、削除件数を返す。両方を省略した場合は何も削除しません |
| `ss_clear_attachments()` | すべての追従を削除し、削除件数を返す |
| `ss_attachments()` | 現在の追従を `(パーツ名, 子)` の組で取得 |
| `ss_part_names()` / `ss_find_part_index(name)` | パックのパーツ名一覧 / パーツインデックス（アセットに無ければ `-1`） |
| `ss_is_part_hidden(name)` | そのパーツが直近の描画フレームで hide かを取得 |
| `ss_is_part_skinned_mesh(name)` | そのパーツがボーンスキンのメッシュか（＝追従先に不向き。下の注意点を参照）を取得。静的情報なので最初のフレーム前でも取得可 |
| `ss_part_transform(name)` | そのパーツの直近の描画フレームの変換を取得（無ければ `None`） |
| `ss_part_quad(part)` / `ss_hit_test_part(x, y, parts)` | そのパーツを描いた輪郭と、ある点にあるパーツを取得（下の **輪郭と当たり判定** を参照） |

> 常時追従させるまでもなく「その瞬間のパーツ位置だけ知りたい」場合（弾の発射位置を取るなど）は、 `ss_part_transform()` を直接呼ぶ方が簡潔です。

> **`show <タグ>` は複製を描画します。** `image` で登録した `SSPlayer` は show のたびに複製されるため、コンストラクタに渡した `attachments=` は複製にも引き継がれますが、後から変数に対して `ss_attach()` を呼んでも編集されるのはテンプレート側で、画面に出ているものには効きません。実行中に貼りたい場合はインスタンスを 1 つ保持し、`show expression player as tag` でそのオブジェクト自体を表示してください。

### 追従のタイミングと精度

子は、一緒に描くフレームと同じ姿勢から置かれるので、**アニメーションから遅れることはありません**。

`ss_part_transform()` は、子を置くのと同じ姿勢を返します。単位はピクセルで、アニメーションの原点からの位置です。原点は、キャンバスの基準点（pivot。[サイズと配置](#サイズと配置) を参照）、`size` を渡したときは箱の中央にあります。

| キー | 意味 |
|---|---|
| `x` / `y` | アニメーション原点を基準とした位置（px）。Y は**下方向が正** |
| `rotation` | 角度（度、**時計回りが正**） |
| `xscale` / `yscale` | 拡縮。**絶対値（常に正）** |

最初のフレームが描画されるまでの間、および描画中のフレームに含まれないパーツについては `None` を返します。パーツが `None` を返した子は、そのフレームでは単に描画されません。

`anchor` は回転・拡縮の基準点も兼ねます。子の回転前サイズは毎フレーム測るので、サイズが変わる子でも anchor は維持されます。手のパーツは手首の角度を持つため、持ち物はまっすぐ立ってしまわないよう、通常は `angle` オフセットを指定して指の向きに沿わせます。

### 輪郭と当たり判定 { #outlines-and-hit-testing }

`ss_part_quad(part)` は、パーツ（名前かインデックス）を直近の描画フレームで描いた輪郭を、`ss_part_transform()` と同じ座標系の 4 つの角 `(x, y)` で返します。順はパーツ自身の絵の左上・右上・左下・右下です。角は姿勢に連れて動くので、回転やスキューのあるパーツの 4 点は正立した長方形になりません。

- **セルのあるパーツ**: 描いた四隅。スキューと頂点変形も含みます。
- **メッシュパーツ**: 頂点を囲む正立した矩形。
- **シェイプパーツ**: サイズをピボットの周りに取った矩形。頂点変形でサイズの外へ出た角は追いません。
- **`None`**: NULL・ボーン・インスタンス・エフェクトのパーツ（どれも自分では何も描きません）、非表示のパーツ、パックに無いパーツ、最初のフレームの前。完全に透明で描いているパーツにも輪郭はあります。

`ss_hit_test_part(x, y, parts=None)` は、同じ座標系の点 `(x, y)` を輪郭に含むパーツのうち一番手前のもののインデックスを返します。どれにも当たらなければ `-1` です。`parts` に名前かインデックスを渡すと対象を絞れます。パックに無い名前は飛ばします。

```renpy
# この点にある Ringo のパーツは？
$ hit = ringo.ss_hit_test_part(20, -150)
$ part = ringo.ss_part_names()[hit] if hit >= 0 else None

# 頭と体だけを対象にする
$ hit = ringo.ss_hit_test_part(20, -150, ["head", "body"])
```

### 反転（鏡像）したパーツ

パーツの姿勢は、回転と拡縮だけに還元できるとは限らず、**鏡像**になることがあります。パーツ自身またはその祖先に SpriteStudio 側で負のスケールが付いている場合に起こり、実際の素材では珍しくありません。

**位置は常に正確で、パーツが向いている方向も正確です** — `rotation` は鏡像かどうかに関わらず、そのパーツ自身の +X 軸の角度を返します。子が受け取れないのは**鏡像そのもの**です。`xscale` / `yscale` は絶対値なので、鏡像を担っている符号が落ち、**`drive_scale` の有無に関わらず子は反転しません**。

ひとつだけ、拡縮の問題には見えない形で現れる帰結があるので把握してください。鏡像は「回転 ＋ Y 軸の反転」として表されるため、**それ自身は回転しておらず、単に左右反転しているだけのパーツ**は `rotation` が `0` ではなく `±180` になり、`xscale` / `yscale` はどちらも正のままです。ここから Y 軸の反転が落ちると半回転だけが残るので、子は**反転ではなく上下逆さまに描かれます**。これは**本当に 180 度回転しているパーツの返り値と完全に同じ**なので、この 3 つの値だけから両者を見分けることはできません。

次のように設計してください。

- **左右対称な子**は影響を受けません。反転しても見た目が同じで、位置と角度は正確だからです。
- **非対称な子**を鏡像パーツに貼る場合は、反転済みの画像を自分で用意するか、鏡像でないパーツに貼り替えてください。
- 姿勢が鏡像かどうかをプレイヤーは報告しません。必要な場合は、元のプロジェクトでそのパーツ**とその親**を確認してください。なお**鏡像は 2 つ重なると打ち消し合う**ため、反転した親の下にある反転したパーツは鏡像ではありません。

> **スプライト全体を反転させると、子も一緒に反転します。** `at Transform(xzoom=-1.0)` はプレイヤーが描き終えた出力に対して働き、追従の合成はその内側で行われるためです。キャラクターが振り向く用途では通常それが望ましい挙動ですが、そうでない場合 — 読めなくなっては困る名前表示やゲージなど — は、追従させるのではなく、プレイヤーを反転させたうえでその要素をプレイヤーの外側に置いてください。

### 注意点

- **子はスプライト全体の手前に描画されます。** パーツ間に差し込むことはできないため、子をキャラクターの体の後ろに回すことはできません。
- パーツ名は、その時点で存在していなくても構いません。現在のアニメーションに無いパーツに対する子は単に描画されず、そのパーツが現れた時点で自動的に追従を始めます。
- パーツ名は、そのプレイヤー自身が再生しているパックのパーツから解決されます。**インスタンスパーツの内部（子アニメーション）のパーツは指定できません**（インスタンスパーツ自体は指定できます）。
- 同名のパーツが複数ある場合は、パック内で**最後**のものが使われます。特定のパーツを狙う必要がある場合は SpriteStudio 側で名前を変えてください。
- **ボーンにバインドされたメッシュ（スキン）パーツには直接追従できません。** ボーンにバインドされたメッシュパーツ（手・顔などの変形パーツ）は、頂点がボーンのスキニングで描かれる一方、パーツ自身の変換はセットアップ時のノード位置（多くはキャラクターのルート付近）に留まります。そのため、こうしたパーツに子を貼ると、対象は画面上の絵ではなくルート付近に吸い寄せられます。その位置に追従させたいときは、SpriteStudio 側でその位置に **NULL パーツ**（ボーンポイント／空パーツ）を 1 つ置き、そのパーツ名を追従先に指定してください。ボーン（armature）やジョイントパーツを指定しても同様に追従できます。`ss_is_part_skinned_mesh("part_name")` でこの種のパーツかどうかを判定でき、`ss_attach` にこうしたパーツを渡すと `log.txt` に一度だけ注意を記録します。ボーンを持たない変形のみ（リジッド）のメッシュは正常に追従でき、この対象にはなりません。
- **パーツの skew（せん断）は追従先に渡りません。** SpriteStudio では skew はパーツ単位の変形で、子パーツには伝搬しません。追従する子もこの「子パーツ」と同じ扱いなので、せん断したパーツに貼った子はその位置・回転・拡縮にのみ追従し、せん断は乗りません。せん断した*親*の下にある子も、その親のせん断の影響を受けません。これはエディタの挙動と一致します。絵自体はせん断されて描画されますが、追従に渡る姿勢からは skew が除かれます。
- 1 つのパーツに複数の子を貼ることができ、1 つのプレイヤーが持てる追従の数にも制限はありません。
- 追従の設定は単純なデータなので、**セーブに保存され、ロールバックしても維持されます**。ロード後に登録し直す必要はありません。
- 描画に失敗した子はそのフレームで読み飛ばされ、スプライト本体を壊すことはありません。

---

## 6. パーツオーバーライド（パーツカラー / セル / 表示指定）

パーツ単位のランタイムオーバーライドは、「このパーツを**今**この色に / このセルに / 非表示に」とスクリプトから指示する機能です。オーバーライドはキーフレームやアニメーションのブレンドよりも優先されるので、アニメーションと取り合いになりません。

```renpy
$ ringo = SSPlayer("ss_assets/Ringo/Ringo.ssab", animation="wait1")

# パーツを赤く着色（1 = Mul）。通常（画像）パーツに適用されます。
$ ringo.ss_set_part_color_override("apple", "#f00", blend_op=1)

# 別のセルを描画させる（セルマップ名は ".ssce" を付けずに指定）。
$ ringo.ss_set_part_cell_override("apple", "Ringo", "effect3")

# パーツを強制非表示にする（子孫にもカスケード）。
$ ringo.ss_set_part_visibility_override("apple_base", True, cascade=True)

# 解除
$ ringo.ss_clear_part_color_override("apple")
$ ringo.ss_clear_all_part_overrides()
```

| メソッド | 説明 |
|---|---|
| `ss_find_part_index(name)` | パーツインデックス。アセットに無ければ `-1` |
| `ss_set_part_color_override(part, color, blend_op=0, priority=1)` | パーツカラーオーバーライド（単色） |
| `ss_set_part_color_override_corners(part, corners, blend_op=0, priority=1)` | 四隅指定版（左上・右上・左下・右下） |
| `ss_set_part_cell_override(part, cellmap_name, cell_name, priority=1)` | 別のセルで描画する |
| `ss_set_part_visibility_override(part, hide=True, cascade=False)` | 強制非表示（`hide=False` でアニメーションに戻す） |
| `ss_clear_part_color_override` / `ss_clear_part_cell_override` / `ss_clear_part_visibility_override` | 1 パーツの 1 オーバーライドを解除 |
| `ss_clear_all_part_overrides()` | そのプレイヤーの全オーバーライドを解除 |
| `ss_cellmap_names()` / `ss_cell_names(cellmap_name)` | セルオーバーライドに指定できるセルマップ名 / セル名の列挙 |

各メソッドの `part` 引数は、**パーツ名**と**パーツインデックス**のどちらでも受け付けます。パーツが不明な場合やランタイムが受け付けなかった場合は `False` を返します。

**色**は Ren'Py の任意の色表現を受け付けます（`"#f00"`、`(255, 0, 0)`、`Color(...)`、パックされた `0xRRGGBBAA` の int）。

セルオーバーライドに指定できるセルマップ名 / セル名は、パック側から列挙できます。

```renpy
$ print(ringo.ss_cellmap_names())       # → ["Ringo", ...]
$ print(ringo.ss_cell_names("Ringo"))   # → ["effect3", ...]
```

> **パーツインデックスの使い方について**: パーツインデックスは同一アセット（同じ `.ssab`）内では安定しているので、頻繁にオーバーライドするなら `ss_find_part_index()` で一度パーツ名をパーツインデックスに解決して、そのインデックスを使い回すことを推奨します。

### 合成モード（blend_op）

`ss_set_part_color_override()` の `blend_op` は、キーフレームのパーツカラーと同じ 4 種です。

| 値 | 合成モード |
|---|---|
| `0` | Mix（既定） |
| `1` | Mul（乗算） |
| `2` | Add（加算） |
| `3` | Sub（減算） |

範囲外の値を渡した場合は設定に失敗し、`False` を返します。

### 優先モード（priority）

パーツカラーとセルのオーバーライドはアニメーションと競合するため、`priority` を取ります（表示指定にはありません。単なる強制非表示フラグで、アニメーションを設定し直すと必ずクリアされます）。

| 値 | 優先モード | 挙動 |
|---|---|---|
| `0` | OverwriteOnNextKeyframe | アニメーションデータが当該アトリビュートを更新するまで、オーバーライドが適用される |
| `1` | HoldUntilNextAnimation（既定） | 現在のアニメーション中は勝ち続け、新しいアニメーションを設定するとオーバーライドが解除される |
| `2` | Permanent | 同じアニメーションデータ（`.ssab`）である間、オーバーライドが適用される（アニメーション変更をまたいでも持続） |

### 注意点

- **カラー**は通常パーツ、**セル**は通常パーツとマスクパーツに適用されます。それ以外の種別のパーツでは黙って無視されます（呼び出し自体は `True` を返します）。
- 色はオーサリングされたパーツカラーと同じ 8bit sRGB 空間として解釈され、アルファはランタイム側で pre-multiply されます。自前で変換せず、オーサリングどおりの色を渡してください。
- セルオーバーライドは設定時に解決されるため、存在しないセルマップ名 / セル名はその場で失敗します（`False` を返します）。
- オーバーライドは、アニメーションを変えたあとも優先モードに従って残るので、意図に合った優先モードを選んでください。
- オーバーライドはセーブデータのロード時に復元されるため、着せ替えの状態がセーブ / ロードをまたいで保たれます。ただしワンショット（`priority=0`）は例外で、一時的な指定という性質上、セーブを跨いでは引き継がれません。
- インスタンスパーツ**配下**のパーツには届きません（子アニメーションは別のプレイヤーとして動作するためです）。インスタンスパーツ自体を強制非表示にした場合は、その配下もまとめて描画されなくなります。

> **オーバーライドの設定が描画に反映されるタイミングについて**: オーバーライドの設定・解除を行うと、再生の停止中 / 一時停止中でも即座に再描画されます。反映のためにフレームを動かす必要はありません。

> [!NOTE]
> **テクスチャ全体 vs. パーツ 1 つ。** ここでの*セル*オーバーライドは、1 つのパーツを同じテクスチャの別セルに差し替えます。実行時に**テクスチャ全体**を差し替えて（衣装やパレットの変更）、そのテクスチャを使う全パーツにまとめて効かせたい場合は、代わりに `ss_set_cellmap_texture()` を使ってください。下記の第 7 章「テクスチャの動的差し替え」を参照してください。

---

## 7. テクスチャの動的差し替え（着せ替え / 表情差分）

アニメーションが参照するテクスチャを、**実行時にスクリプトから**差し替えます。元データには手を加えません。着せ替えや動的な表情差分はこれで実現できます。**同じレイアウト**の別アトラスを用意し、パック本来のテクスチャの代わりにバインドします。

これは上記のパーツオーバーライドとは別物です。*セル*オーバーライドは**1つのパーツ**を同じテクスチャの別セルに差し替えますが、テクスチャ差し替えは、そのテクスチャが描画される箇所すべてで**テクスチャ全体**を差し替えます。

```renpy
$ ringo = SSPlayer("ss_assets/Ringo/Ringo.ssab", animation="wait1")

# "Ringo" セルマップの代わりに別アトラスをバインド。
$ ringo.ss_set_cellmap_texture("Ringo", "ss_assets/Ringo/Ringo_night.png")

# パック本来のアトラスに戻す。
$ ringo.ss_set_cellmap_texture("Ringo", None)
```

| メソッド | 説明 |
|---|---|
| `ss_texture_names()` | 差し替え可能なテクスチャ名（すべてのセルマップ、およびテクスチャ変更の差し先）の一覧 |
| `ss_set_cellmap_texture(name, texture)` | `name` がバインドするアトラスを差し替える。`texture` は任意の displayable（画像名 / `"file.png"` / Displayable）。`None` で元に戻す |
| `ss_get_cellmap_texture(name)` | 現在 `name` を上書きしている displayable。未上書きなら `None` |

`name` は**セルマップ名**（`.ssce` を付けない、例 `"Ringo"`）または**テクスチャのファイル名**（例 `"common.png"`）です。有効な名前は `ss_texture_names()` で列挙できます。未知の名前は `False` を返します。

### 注意点

- **同一サイズ・同一レイアウト前提。** 差し替え先は元と同じサイズ・同じセルレイアウトのアトラスであることを前提とします。セル矩形と UV は元のまま返るため、解像度が異なると同じピクセル矩形が別の領域をサンプルします。任意の画像ではなく、リスキン用のアトラスを差し込んでください。
- **パーツ単位ではなくテクスチャ単位。** 差し替えは、このプレイヤー内でそのテクスチャが描かれる箇所すべてに効きます。同じファイルをバインドするインスタンスの子アニメーションも含みます。1つのパーツだけを差し替えたい場合はセルオーバーライドを使ってください。
- **テクスチャ変更にも効く。** アニメーション自身がタイムライン上でテクスチャを切り替える（オーサリングされた*テクスチャ変更*）場合も、セルマップを差し替えればそのフレームまでカバーされます。ここではセルマップとそのテクスチャ変更の差し先は同じ画像に解決されるためです。
- **セーブ / ロードをまたいで保たれる。** スクリプトから設定した差し替えはセーブデータのロード時に復元されるため、着せ替えの状態が保持されます。
- 差し替えの設定・解除を行うと、再生の停止中 / 一時停止中でも即座に再描画されます。

---

## 8. アニメーションイベント（ユーザーデータ / シグナル）の処理
SpriteStudio側で設定した「ユーザーデータ」や「シグナル」の情報をRen'Py側で受け取ることができます。これにより、特定のフレームで効果音を鳴らしたり、スクリプトの進行を同期させたりすることが可能です。

### コールバック（イベント駆動）による受け取り
`SSPlayer` のインスタンス生成時に、各イベントに対応した関数を渡すことで、特定のタイミングで処理を発火させることができます。

```python
init python:
    def my_signal_handler(player, frame, signal):
        print(f"シグナルを受信: コマンド={signal.command_id}, 引数={signal.params}")

    def my_finish_handler(player):
        print("アニメーションが最後まで再生されました")
```
```renpy
# コールバックを登録して再生
image boss = SSPlayer(
    "ss_assets/Boss/Boss.ssab",
    on_signal=my_signal_handler,
    on_animation_finished=my_finish_handler
)
```

**利用可能なコールバック引数:**
- `on_user_data`: ユーザーデータ到達時に呼ばれる。イベントは、キーが設定した値を `integer`・`string`・`point`（`(x, y)`）・`rect`（`(left, top, right, bottom)`）に持つ。キーが設定していない値は `None`
- `on_signal`: シグナル到達時に呼ばれる
- `on_audio`: 音声再生指定フレーム到達時に呼ばれる。音はプレイヤー自身が鳴らすので、ここでは字幕のように音に合わせた処理を書き、同じ音をもう一度鳴らさない
- `on_animation_finished`: 指定した `loop` をすべて再生し終えたときに1回呼ばれる。無限ループでは発火せず、停止操作でも発火しない
- `on_animation_looped`: ループ完了ごと（1周回るごと）に呼ばれる。最終周はループせず `on_animation_finished` になる
- `on_animation_started`: `ss_play()` で再生を始めたとき、プレイヤーがもう一度表示されて最初から再生するとき、シーケンスが次のアニメーションへ進んだときに呼ばれる。最初に表示されたときに始まるアニメーションでは呼ばれない

> [!NOTE]
> コールバックは描画スレッドから、パーツ単位のイベントは `cb(player, frame_index, event)`、開始/終了/ループ系は `cb(player)` の形で呼ばれます。`frame_index` はキーが **置かれている** フレームであって、検出されたフレームとは限りません（1 回の更新で複数フレームをまたぐことがあり、その間のキーはすべてそこで発火します）。イベント自身は `part_index` と `part_name` を持ちます（パックにそのパーツの名前が無い場合は `None`）。ロールバック（rollback）時のピクル化のため、ラムダやローカル関数ではなくモジュールレベルの関数を渡してください。コールバックはそのフレームが描かれるときに呼ばれ、Ren'Py はゲームメニューの下でもシーンを描き続けるので、プレイヤーがセーブ画面を開いている間に呼ばれることもあります（SpriteStudio の音がそこでも鳴り続けるのと同じです）。コールバックでは、ラベルへのジャンプや呼び出しではなく、変数の設定や `renpy.notify()` のように、いつ起きても構わない処理を行います。

> [!NOTE]
> **[アニメーションのブレンド](#mixing-animations)中のイベント。** イベントはそれぞれ 1 つのアニメーションから出ていて、それを出したアニメーションのハンドルを `source` に持っています（`ss_track_main_source()` / `ss_add_track_source()` が返すものと同じハンドルです）。既定でイベントを出すのはトラック 0 のアニメーションだけです。トラック 0 のクロスフェードでは、それは入ってくる側で、フェードの最初のフレームから出します。出ていく側はフェードの開始と同時に出さなくなるので、フェード中に出ていく側が通過するイベントは報告されません（イベントを数えているゲームでは差が出ます）。`ss_set_track_outgoing_event_threshold(0, 0.5)` にすると、トラック 0 のフェードの前半は出ていく側も出します（設定は残ります）。重ねたアニメーションに出させるには `ss_set_source_event_threshold(handle, 0.0)` を使います。

※ ポーリングベース（`ss_poll_events()`）での受け取り方については、デモプロジェクトの [`scene_viewer.rpy`](https://github.com/cri-middleware/SSPlayerForRenPy/blob/HEAD/game/scene_viewer.rpy) 内 `ss_drain_events()` などの実装をご参照ください。

---

## 9. 便利機能

### 一発再生を手軽に（`ss_play_once`）
任意の `.ssab` を一度だけ再生（エフェクトでも全画面カットシーンでも）。`wait=True` で再生し終わるまで待ってから自動で消します。待たずに出したものは、`ss_play_once` が返すタグ（`tag=` を渡したならそのタグ）を `ss_hide_once(tag)` に渡して消せます。
```renpy
$ ss_play_once("ss_assets/ParticleEffect/e038.ssab", "hit",
               at=Transform(xcenter=640, ycenter=360), wait=True)
```
`ss_duration("…/Ringo.ssab", "attack1")` はそのアニメ1周の秒数を返すので、表示中キャラの「再生して待つ」は `show ringo attack` ＋ `$ renpy.pause(ss_duration(...))` で書けます。

### 動作確認（診断）
開発者モードでは起動時に`[SSPlayer] native runtime loaded | N pack(s): …` がログ出力されます。コンソール（Shift+O）で `ss_diagnostics()` を呼ぶと、ランタイムの状態と検出済みパック一覧を確認できます。`.ssab` が読めない場合は、パス（`game/` からの相対）を含む分かりやすいエラーになります。

---

## 10. SpriteStudio Browser (Shift+B)：一覧・プレビュー・スニペット生成

開発者モードで **Shift+B** を押すと **SpriteStudio Browser** が開きます。「どのパックを、どう再生すればいいのか？」を数クリックで解決する組み込みインスペクタです。開発者モード限定（リリースビルドではホットキーが無効）で、実行中のゲームにオーバーレイ表示されるため、いつでも呼び出せます。

> [!TIP]
>
> <video autoplay loop muted playsinline width="100%">
>   <source src="assets/2-asset_browser.webm" type="video/webm">
> </video>
> <img src="assets/2-asset_browser.webp" alt="起動中のデモに重ねて開いた SpriteStudio Browser で Ringo のパックを選ぶとプレビューで再生され、アニメーション名をクリックすると切り替わり、Save snippet で生成されたスニペットがプロジェクトフォルダの ss_snippets.txt に書き出され、テキストエディタで開かれる。" width="100%" style="display: none;" loading="lazy">

ウィンドウは3ペイン構成です。

1. **パック一覧（左）**：`ss_assets/` と Auto Importer の `ss_output_dir` の下にある全 `.ssab`（`.rpa` アーカイブ内も含む）。クリックで選択します。
2. **ライブプレビュー（中央）**：選択したアニメーションが実際に再生されます（静止サムネイルではありません）。あわせて `animations`（数）・`fps`・`effects` の有無・外部インスタンスパックといったメタ情報を表示。一覧のアニメをクリックすれば即座に切り替わります。パックは、作成時のキャンバス全体がプレビュー枠に収まる大きさで、中央に開きます。キャンバスが大きくても小さくても同じで、倍率表示の 100% はこの大きさです。**1:1** ボタンで実寸表示に切り替えられ（このときの 100% は実寸）、**Fit** で元に戻ります。選んだ方は、ほかのパックを選んでも保たれます。スプライトは **ドラッグ** で移動、**ホイール**（または `+` / `-` キー）で 16 倍まで拡大縮小でき、**Reset view** ボタンか `0` キーで開いたときの表示に戻ります。拡大縮小しても再生は途切れず、同じパック内でアニメを切り替える間は倍率が保たれます。
3. **スニペット（右）**：**ロール**（Character / One-shot / UI）を選ぶと、そのパック用の貼り付け可能な `.rpy` スニペットが生成されます。デフォルトのロールはパック内容から推定される（例：エフェクトのみのパックは One-shot）ため、アニメを見ながら用途を選べます。

**Save snippet -> ss_snippets.txt** を押すと、スニペットはプロジェクト直下の **`ss_snippets.txt`** に追記され、クリップボードにもコピーされるので、そのままスクリプトへ貼り付けられます。**Esc** で閉じます。

一覧に出たものは表示パスそのままで読み込めます（[Auto Importer](import.md) が生成した直後のパックも、インポート時に索引が更新されるため含まれます）。

### Auto Importer と連動する

新しいパックを取り込むのに再起動は不要です。`SpriteStudio_Source/` に新規プロジェクトを置けば、次のリロードで [Auto Importer](import.md) が変換して索引を更新します。[ホットリロード](import.md#ホットリロード)がオンなら（起動ごとに **Shift+R** を 1 回）、そのリロードも自動で走ります。ブラウザを開き直せば（**Shift+B**）、新しいパックが一覧に現れ、その場でプレビューできます。

> [!TIP]
>
> <video autoplay loop muted playsinline width="100%">
>   <source src="assets/3-asset_browser_autoimport.webm" type="video/webm">
> </video>
> <img src="assets/3-asset_browser_autoimport.webp" alt="SPR フォルダを SpriteStudio_Source/ へドラッグすると、ゲームが自動でリロードされる間にコンバートされ、SpriteStudio Browser にそのパックが並び、1 つを選ぶと再生される。" width="100%" style="display: none;" loading="lazy">
