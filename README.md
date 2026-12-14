# Fuwamoji ふわもじ ♡

软乎乎的可爱颜文字素材站：点一下卡片就复制，能收藏、看复制记录，还能把在别处看到的颜文字「＋ 收进来」。

## 文件
- `index.html`：整个网站（样式、脚本、素材都在这一个文件里）
- `favicon.svg`：网页小图标

## 加素材
打开 `index.html`，找到 `<script type="text/plain" id="data">` 这一段：
- `@kao 开心` 这样的一行表示「种类 + 主题」，下面每行一个素材
- 种类：`short` 短装饰、`long` 长装饰、`kao` 颜文字、`art` 多行图、`txt` 文字装饰（单行）、`txt2` 文字装饰（多行）
- 多行图之间用一行 `~~` 隔开
- 文字装饰里的 `{}` 会换成网页上「装饰字」框里输入的字

## 上线
推送到 `main` 后，GitHub Actions 会自动把网站发布到 GitHub Pages。
也可以把 `index.html` 和 `favicon.svg` 放进一个文件夹，直接拖到 Netlify 之类的静态托管网站上线。
