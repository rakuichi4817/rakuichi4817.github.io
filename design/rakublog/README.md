# RakuBlogのロゴとOGP画像を編集する

SVGをInkscapeで開くと、［レイヤーとオブジェクト］に「神戸ポートタワー」「笑いの仮面」「泣きの仮面」などが並びます。FigmaやIllustratorでもグループごとに編集できます。各ファイルは単体で開けます。

## 用途別のファイル

| 用途 | SVG | サイズ（px） |
| --- | --- | --- |
| 正方形アイコン | [G3-icon.svg](G3-icon.svg) | 1024 × 1024 |
| ヘッダー・明るい背景用 | [G3-header-light.svg](G3-header-light.svg) | 640 × 660 |
| ヘッダー・暗い背景用 | [G3-header-dark.svg](G3-header-dark.svg) | 640 × 660 |
| OGP・ブログ名が1行 | [N17-ogp.svg](N17-ogp.svg) | 1200 × 630 |
| OGP・ブログ名が2段 | [N16-ogp.svg](N16-ogp.svg) | 1200 × 630 |
| ファビコン用の透過マーク | [symbol.svg](symbol.svg) | 512 × 512 |
| ホーム画面用のアイコン | [symbol-icon.svg](symbol-icon.svg) | 1024 × 1024 |
| ポートタワー単体 | [port-tower.svg](port-tower.svg) | 630 × 1324 |
| 「RB」の正方形アイコン | [F2-icon.svg](F2-icon.svg) | 1024 × 1024 |

## 編集のポイント

- **タワー**：全ファイルに同じ形のタワーを入れています。「神戸ポートタワー」を開くと、左右の格子やタイヤを個別に選べます。各SVGは独立しているため、共通の修正はほかのファイルにも反映してください。
- **文字**：「RakuBlog」の中に「Raku」と「Blog」があり、さらに1文字ずつ選べます。字形を保つために文字を図形化しているので、キーボードでの打ち替えには新しいテキストを作成してください。
- **色**：「背景」を非表示にすると背景が透明になります。ヘッダーの2点とマーク、タワー単体は最初から背景が透明です。
- **書き出し**：SVGを原稿として残し、ページ全体を書き出します。ヘッダーは64 × 66 pxで、ファビコンは16・32・48 pxで見え方を確認します。OGPは1200 × 630 pxのJPEGにし、中央の630 × 630 pxにマークと文字が収まっているか確認します。

OGPの仮面と水面、N16の文字は元画像の輪郭に沿って描き直しています。元のJPEGとは輪郭がわずかに異なります。

## ブログに反映する

このフォルダのSVGは編集用です。ブログで使うファイルを更新するには、リポジトリのルートから見て次の場所に書き出します。

| 原稿 | ブログで使うファイル |
| --- | --- |
| `G3-header-light.svg` | `assets/img/rakublog-logo.svg` |
| `N17-ogp.svg` | `assets/img/rakublog-cover.jpg`（共通のOGP画像。サムネイルが未生成のときも使用） |
| `symbol.svg` | `static/` 内の `favicon.svg`、`favicon.ico`、`favicon-16x16.png`、`favicon-32x32.png`、`favicon-48x48.png` |
| `symbol-icon.svg` | `static/apple-touch-icon.png`（180 px）、`static/android-chrome-192x192.png`、`static/android-chrome-512x512.png` |

ヘッダーのSVGは、一番外側の `svg` 要素にだけ `fill` を指定します。ダークモードの色は `assets/css/custom.css` で切り替えます。ファビコンのSVGは、ファイル内の `prefers-color-scheme` でブラウザの配色に合わせます。

## 記事のサムネイルを作る

普段はブログのルートで次のコマンドを実行するだけです。

```sh
mise dev
```

個別画像のない記事のサムネイルを作ってから、プレビューを起動します。GitHub Pagesへの公開時にも自動で作ります。プレビュー中にタイトルやロゴを変更したら、`Ctrl+C` で止めて、もう一度 `mise dev` を実行してください。画像だけ更新する場合は `mise thumbnails` でも実行できます。

初回はネット接続が必要です。`uv` がPython 3.15とライブラリを用意し、`scripts/thumbnails.py` がGoogle Fontsから「Zen Kaku Gothic New」のBlackを取得します。フォントは `resources/_gen/thumbnails/` に保存して再利用します。

### 自分で用意した画像を使う

記事と同じフォルダに `featured.jpg` などの画像を置きます。別のファイル名を使う場合は、`index.md` のフロントマターに `featureimage: "photo.jpg"` のように指定します。

記事の `title` とヘッダーのロゴから作った `featured-rakublog.webp`（1200 × 800 px）は、`index.md` と同じフォルダに保存します。このファイル名は自動生成専用で、Gitの管理対象外です。手動で画像を指定したり、ファイル名に `feature`、`cover`、`thumbnail` を含む画像を追加したりすると、次回の生成時に以前の自動生成画像を取り除きます。`hideFeatureImage: true` の記事も生成対象外です。

### 記事ページとSNSの画像を設定する

通常は記事の冒頭やSNSのプレビューにもサムネイルが使われます。タイトルを記事の冒頭に二度表示せず、SNSでは共通のOGP画像を使う場合は、フロントマターに次の2行を追加します。

```yaml
showHero: false
images: ["img/rakublog-cover.jpg"]
```
