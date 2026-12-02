# 🚀 導入ガイド (Setup Guide)

本ドキュメントは、「**利用者**」向けの手順です。パッケージをそのままご自身のゲームプロジェクトに導入する手順を解説します。カスタマイズを行いたい方は [ビルドガイド](development/build.md) をご参照ください。

## 1. 必要環境
- **Ren'Py**: バージョン 8.x 系 (Python 3 ベース) が必要です。
- **SpriteStudio**: SpriteStudio 7.6 以上で作成したプロジェクト。

## 2. ライブラリの配置
最新パッケージ — [`SSPlayerForRenPy.zip`](https://github.com/cri-middleware/SSPlayerForRenPy/releases/latest/download/SSPlayerForRenPy.zip)（恒久リンク・常に最新リリース。特定バージョンは [GitHub Releases](https://github.com/cri-middleware/SSPlayerForRenPy/releases) から）— をダウンロードして展開し、中にある **`spritestudio/`** フォルダを、ご自身のプロジェクトの `game/` ディレクトリ内にそのままコピーしてください。

> **内部構成**: このフォルダには Ren'Py のスクリプト（`spritestudio.rpy` など）とその Python モジュール、各プラットフォーム向けのネイティブライブラリ（Windows / macOS / Linux、Android、iOS、Web）がすべて含まれています。同じリリースのこのドキュメント（英語の Markdown。`README.md` と `docs/`）も入っていて、オフラインで読めます。ビルドしたゲームからは、`spritestudio.rpy` がドキュメントを除外します。

## 3. SpriteStudio のプロジェクトの変換
SpriteStudio で作成したアニメーションプロジェクト (`.sspj`) は、どの SpriteStudio Player でも共通のランタイム形式 `.ssab` にして再生します。

`game/` と同じ階層に `SpriteStudio_Source/` フォルダを作り、SpriteStudio のプロジェクトを `.sspj` だけでなくフォルダごとコピーします。Ren'Py ランチャーで **プロジェクトの起動** を押すと、ゲームが始まる前に Auto Importer が `game/ss_assets/<プロジェクト名>/` へ変換します。

Ren'Py を起動せずに変換するには、**SSConverter GUI**（プロジェクトをドロップして変換するデスクトップアプリ）、**`ssconverter-cli`**（バッチスクリプトや CI 向け）、**`ssconverter-web`**（ブラウザ上で、インストール不要）を使い、出力したフォルダを `game/ss_assets/` に置きます。

詳しくは **[アセットの取り込み](import.md)** をご参照ください。

これで導入は完了です。実際の呼び出し方については [再生と制御](usage.md) をご参照ください。

## 4. アップデートとアンインストール

**アップデートでは `game/spritestudio/` フォルダを丸ごと入れ替えます。既存のフォルダを削除してから、新しいフォルダを配置してください。**

Ren'Py は `.rpy` を同じ場所の `.rpyc` にコンパイルし、`.rpy` が無くなった後もその `.rpyc` を実行し続けます。先に古いフォルダを削除すると、新しいバージョンのスクリプトとライブラリだけが残ります。

1. プロジェクトから `game/spritestudio/` を削除します。
2. 新しい `SSPlayerForRenPy.zip` を展開し、中の `spritestudio/` フォルダを `game/` にコピーします。
3. 開発者モードでゲームを起動し、プロジェクトのフォルダの `log.txt` にある `[SSPlayer] native runtime loaded` の行（またはコンソール **Shift+O** から `ss_diagnostics()`）で読み込みを確認します。詳しくは [再生と制御](usage.md) をご覧ください。

`SpriteStudio_Source/` のプロジェクトと `game/ss_assets/` の変換済みデータはこのフォルダの外にあるので、削除してもどちらも消えません。次の起動で、すべてのプロジェクトが新しいコンバーターでもう一度変換されます（[アセットの取り込み](import.md)）。

**アンインストール**する場合は `game/spritestudio/` を削除してください。パッケージング設定はフォルダ自身が持っているため、フォルダ内に残るものはありません。ご自身で追加したもの — `options.rpy` の `.ssab` 分類設定（[ゲームのエクスポート](export.md) 参照）、コンバート済みデータ、スクリプトの `show` 行や `SSPlayer(...)` の呼び出し — はそのまま残るので、不要になった時点で削除してください。
