---
title: "ブログで使ってるBlowfishとHugoをアプデ"
date: 2027-01-01T15:30:00+09:00
lastmod: 2027-01-01T15:30:00+09:00
description: "Blowfish 3.17.0とHugo 0.173.2にアップデートしました。雑誌風のレイアウトや画像の最適化、サイト内検索の設定例を紹介します。"
summary: "年末の振り返りを書き終えたので、今度はブログの模様替え。"
draft: false
categories:
  - テック系
tags:
  - Hugo
---

あけましておめでとうございます🎍

[2026年の振り返り](/posts/2026/2026-summary/)を書き終えた勢いで、今度はブログ自体をいじっておりました。AIのおかげで、今まで手が回らなかったテーマの変更点も追いやすくなりました。ほんと、いい時代です。

このブログは[Hugo](https://gohugo.io/)で作っていて、テーマには[Blowfish](https://blowfish.page/ja/)を使っています。どちらもしばらく更新していなかったので、2026年末時点の最新版にアップデートしました。

| 対象 | 更新前 | 更新後 |
| --- | --- | --- |
| Blowfish | 2.103.0相当 | 3.17.0 |
| Hugo | 0.160.0 | 0.173.2 |

[Blowfishに乗り換えたとき](/posts/2023/new-theme/)と同じく、今回も気になった機能をいくつか紹介します。

## トップページを雑誌風にする「magazineView」

まずは、[Blowfish 3.16.0](https://github.com/nunocoracao/blowfish/releases/tag/v3.16.0)で追加された `magazineView` をトップページの「最近の記事」に使ってみました。最新の1件を大きく表示して、その下にほかの記事をカード形式で並べられます。

更新前（左）と更新後（右）で、最新記事のサムネイルの大きさを見比べてみてください。

{{< gallery >}}
{{< figure src="home-before.webp" figureClass="grid-w50" caption="更新前" alt="更新前。振り返り、キーボード掃除、観劇メモのカードが同じ大きさで横に並ぶ" >}}
{{< figure src="home-after.webp" figureClass="grid-w50" caption="更新後" alt="更新後。最新記事のサムネイルとタイトルが大きく表示され、その下にほかの記事が並ぶ" >}}
{{< /gallery >}}

ちなみに、ヴィッセル神戸の背景写真と真ん中のアイコンは、以前からBlowfish標準の設定で表示しています。プロフィール周りの余白や文字サイズだけ `custom.css` で微調整しています。

`config/_default/params.toml` の設定を抜粋するとこんな感じです。

```toml
[homepage]
  layout = "background"
  showRecent = true
  showRecentItems = 7
  magazineView = true
```

なんで中途半端に7件なのかというと、最新の1件を大きく表示して、残りの6件をPCで3列×2段に並べたかったからです。

### サムネイルのフィッティング

縦長の写真を横長のサムネイルに使うと、上下が切れてしまうことがあります。枠と画像の縦横比が違っても、写真全体を見せたいときってありますよね。

そんなときに便利なのが、同じく3.16.0で追加された `imageFit` と `imageFitFeature` です。記事の冒頭と一覧のカードで、それぞれ画像の見せ方を変えられます。最近のWebアプリでも、こういう機能をよく見かける気がします。

どちらも画像全体を枠に収めたい場合は、記事のFront Matterにこう書きます。

```yaml
imageFit: contain         # 記事の冒頭
imageFitFeature: contain  # 一覧のカード
```

## 画面に合ったサイズのWebPを配信する

サムネイルつながりでもう1つ。画面の幅に合わせて、読み込む画像のサイズも自動で切り替わるようになりました。

Blowfish 3.16.0からは、元の写真を1枚用意しておけば、ブログをビルドするときにHugoがサイズの違うWebP画像を何種類か作ってくれます。

ページを開くと、ブラウザがその中から表示に合ったサイズを選んでくれます。記事内の写真や背景画像にも同じ仕組みが使われています。

で、実際どれくらい変わるのか。[2025年の振り返り](/posts/2025/2025-summary/)に使っているF1の写真を、トップページのサムネイルで比べてみました。

- 更新前：4,032 × 3,024px、**14.56MBのPNG**
- 更新後：400 × 300px、**約20KBのWebP**

サムネイル1枚で14MBも読み込んでいたとは...。

`params.toml` を見てみると、ご丁寧に画像の最適化を無効にしておりました。

```toml
disableImageOptimization = true
```

試しに、アップデート後もこの1行を残した場合と、削除した場合を比べてみました。トップページと「2026年の振り返り」で読み込む画像の合計サイズがこちらです。

| 画像最適化 | トップ | 振り返り |
| --- | ---: | ---: |
| 更新前・無効 | 15.53 MB | 18.01 MB |
| 更新後・無効 | 15.59 MB | 18.01 MB |
| 更新後・有効 | **0.26 MB** | **0.63 MB** |

いずれも元画像を圧縮する前に、画面幅390px、デバイスピクセル比1のChromiumで計測しました。{{< sidenote >}}ページの末尾まで画像を読み込み、`main` 内の `img` 要素ごとにブラウザが選んだ画像（`currentSrc`）のファイルサイズを合計しました。同じURLは1回だけ数え、外部サイトの画像は除外。1MB＝100万バイトです。{{< /sidenote >}}

最適化を無効にしたままだと、アップデートしてもほぼ変わらず。この1行の影響がでかい...。

「2026年の振り返り」でも、なぜこんなに差が出たのか。記事の最後を見てみると、関連記事に「2025年の振り返り」が載っているんですよね。ここにも例のF1の写真が...。

このブログでは、GitHub ActionsでHugoを実行し、ビルドの成果物（`public/` の中身）をGitHub Pagesで公開しています。

[GitHub Pagesで公開できるサイトの上限は1GB](https://docs.github.com/ja/pages/getting-started-with-github-pages/github-pages-limits)です。この上限が適用されるのは `public/` の中身で、Gitの履歴などは含まれません。

ただ、今の設定だとHugoが生成したWebPと一緒に元画像も `public/` に入ります。さすがに1枚14MBはでかすぎるので、ついでにリポジトリにあった元画像も圧縮しておきました。

## ちょっとした余談やリンクを載せるショートコード

### 本文の途中に補足を入れる「sidenote」

個人的にいいなと思ったのが、この記事でも使っている `sidenote` です。試しに、この文の後ろにある「＋」を押してみてください。{{< sidenote >}}イエーイ！！見てる～～？{{< /sidenote >}}

わざわざ本文に書くほどでもないけど、ちょっと書いておきたい。そんなときに使えそうです。Markdownにはこう書くだけ。

```markdown
本文です。{{</* sidenote */>}}ここに補足を書きます。{{</* /sidenote */>}}
```

### リンク先をカードで表示する「linkCard」

もう1つ、`sidenote` と一緒に3.16.0で追加されたのが `linkCard` です。せっかくなので、このショートコードの使い方が載っているBlowfishの公式ページを貼ってみます。

{{< linkCard url="https://blowfish.page/ja/docs/shortcodes-cards/" >}}

以前はこういうリンクカードを載せたいとき、[Iframely](https://iframely.com/)というサイトで埋め込み用のコードを作って、記事に貼り付けていました。

それが今では、`linkCard` にURLを指定するだけ。リンク先のタイトルや説明文、画像も取得してくれます。

```markdown
{{</* linkCard url="https://blowfish.page/ja/docs/shortcodes-cards/" */>}}
```

ついでに、過去の記事5本に埋め込んでいたYouTube動画7本も、`youtubeLite` に切り替えました。こちらはv2の頃からあるショートコードで、再生するまでプレーヤーを読み込みません。

## どこまで読んだか分かるプログレスバー

ここまで読んでくださった方、画面の一番上に細いバーが伸びているのにお気づきでしょうか。スクロールに合わせて、記事のどのあたりまで読んだかを教えてくれます。

[Blowfish 2.106.0](https://github.com/nunocoracao/blowfish/releases/tag/v2.106.0)で追加された機能です。`params.toml` の `[article]` に `showReadingProgress = true` と書くと表示されます。毎年長くなりがちな振り返り記事なんかには、ちょうどいいかと。

## サイト内検索の改善

Blowfishはもともとサイト内検索にFuse.jsを使っています。3.16.0からは、同じ検索窓でHugo標準の検索機能も使えるようになったので、試してみました。

今回使っている[Hugo 0.173.2](https://github.com/gohugoio/hugo/releases/tag/v0.173.2)では、日本語・中国語・韓国語の1文字検索に関する不具合も修正されています。

試しにブログ右上の虫眼鏡を押して、「劇」と1文字だけ入力してみてください。「観劇」タグと一緒に、劇団四季の『マンマ・ミーア！』や『アラジン』の記事が出てきます。

Hugoのサイト内検索は[0.172.0](https://github.com/gohugoio/hugo/releases/tag/v0.172.0)で実験的に追加された機能です。ビルド時にHugoが作った検索用のデータを使って、ブラウザ上で記事を探せます。

[Blowfish 3.17.0はHugo 0.169.0以上で動きます](https://github.com/nunocoracao/blowfish/blob/v3.17.0/config.toml)。ただし、Hugo標準の検索機能も使うには、検索結果に日付などを付けられるようになった[0.173.0](https://github.com/gohugoio/hugo/releases/tag/v0.173.0)以降が必要です。

Blowfish側の `enableSearch = true` はそのままに、`config/_default/hugo.toml` に以下を追加しました。これまでと同じく、記事に加えてタグやカテゴリのページも検索対象にしています。

```toml
[search]
  enable = true

  [[search.includes]]
    kind = "*"
```

## アップデートを機に見直したところ

### スマホで本文にたどり着くまで

気づけば振り返り記事もシリーズ9本目。以前はスマホで記事を開くと、まず私のプロフィールがあって、目次があって、過去の振り返り記事がずらっと並んでいました。肝心の本文はどこやねんと。

{{< tabs >}}
{{< tab label="振り返り記事" >}}
{{< gallery >}}
{{< figure src="article-before.webp" figureClass="grid-w50" caption="更新前" alt="タイトルの下に著者紹介とシリーズ一覧が続き、最初の画面に本文が入らない" >}}
{{< figure src="article-after.webp" figureClass="grid-w50" caption="更新後" alt="目次とシリーズ欄のすぐ下に本文と最初の見出しが見える" >}}
{{< /gallery >}}
{{< /tab >}}
{{< tab label="タグ一覧" >}}
{{< gallery >}}
{{< figure src="tags-before.webp" figureClass="grid-w50" caption="更新前" alt="タグごとに大きなカードが縦に並び、最初の画面には4件ほどしか収まらない" >}}
{{< figure src="tags-after.webp" figureClass="grid-w50" caption="更新後" alt="Python、Work、環境構築など、記事数の多いタグから横に詰めて表示される" >}}
{{< /gallery >}}
{{< /tab >}}
{{< /tabs >}}

ということで、著者紹介を記事の最後に移して、シリーズの一覧を折りたたみました。どちらもv2の頃からある設定です。

```toml
[article]
  showAuthorBottom = true
  seriesOpened = false
```

幅390pxの画面で比べると、ページの上端から本文までの距離は約1,002pxから約517pxに。高さ844pxの画面でも最初の見出しまで見えています。

もう片方のタブは[タグ一覧](/tags/)です。以前は「APScheduler」「AWS」「Boto3」「CI/CD」でほぼ1画面。今は記事数の多いタグから横に詰めて並べています。

ちなみに、このようにタブの中にギャラリーを入れると、タブを切り替えたときに画像が下の文章に重なることがあったそうです。[Blowfish 3.17.0](https://github.com/nunocoracao/blowfish/releases/tag/v3.17.0)で修正されています。

ほかにも、記事を探しやすくするために、以下の設定を見直しました。

- スマホのメニューは[Blowfish 3.0.0](https://github.com/nunocoracao/blowfish/releases/tag/v3.0.0)で追加されたドロップダウンに変更。
- [カテゴリ一覧](/categories/)では `showArticles` を使って、カテゴリごとに最新の記事を最大3件表示。
- 年をまたぐ[シリーズ](/series/)は、続けて読めるように年ごとの区切りを削除。

### 公開日と更新日時

公開日と更新日時は、記事のFront Matterに `date` と `lastmod` を書いて管理することにしました。

既存の記事65本のうち、更新日が入っていたのは[FastAPIとMkDocsの記事](/posts/2023/poms-02/)だけ。残りの64本は `lastmod` に公開日時と同じ値を入れています。

両方が同じときは公開日だけを表示します。公開した日のうちに追記したときも、`lastmod` に時刻まで書けば、記事のタイトルの下に更新日時が出ます。

## おわりに

今回はブログをいじったおかげで、年始早々、記事が1本増えました（笑）。

ブログのメンテナンスとなると、どうにも腰が重くて...。AIコーディングのおかげで、こういうところにも手が回るようになって本当に助かります。書きたいものに集中できるのはいいことですね。

では、また～🐏
