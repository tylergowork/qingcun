# 轻存 LumaSave

[访问官网](https://tylergowork.github.io/qingcun/) · [使用指南](https://tylergowork.github.io/qingcun/help/) · [隐私政策](https://tylergowork.github.io/qingcun/privacy/) · [使用条款](https://tylergowork.github.io/qingcun/terms/) · [组件许可与源码下载](https://tylergowork.github.io/qingcun/licenses/)

本仓库提供 GitHub Pages 静态官网、原创样片《松湖日落》以及对应版本的第三方许可与源码包。扩展业务代码独立管理。站点不处理用户下载任务，不包含分析或广告脚本。

网站以 main 分支根目录发布。无需构建，保留目录层级即可预览。更新二进制组件时同步维护 licenses 目录、来源、许可和校验值，保留历史版本的对应源码。

相关组件分别按许可页列明的条款提供。轻存品牌、标识及原创网站素材保留权利，样片使用范围见使用条款。

## Multilingual site

Run `python3 tools/build.py` from the repository root and commit the generated pages and sitemap together with their sources. The build uses the Python standard library. Each locale has its own static URLs and metadata. The home page matches the browser language, and a manual selection is saved locally for this site. Other locales fall back to English.

Edit the translated text in `locales/`, and edit the localized layout in `tools/build.py`. The original long-form pages in `templates/` are maintained separately. Keep the translated summaries aligned with the originals.
For the mobile language regression check, install Playwright for development with `npm install --no-save --package-lock=false playwright`, install Chromium with `npx playwright install chromium`, then run `node tools/check.cjs`. The test uses a disposable browser and local files only.
