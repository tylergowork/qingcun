// 在隔离的浏览器中加载静态文件，逐个检查小屏菜单、手动切换和记忆行为。
const { chromium } = require('playwright')
const { readFile } = require('node:fs/promises')
const { resolve, sep } = require('node:path')
const assert = require('node:assert/strict')
const config = require('./config.json')
const root = resolve(__dirname, '..')
const base = 'http://localhost/' + config.site + '/'

async function check() {
  const browser = await chromium.launch({ channel: 'chromium', headless: true })
  try {
    const tab = await browser.newPage({ locale: 'zh-HK', viewport: { width: 375, height: 812 } })
    tab.setDefaultTimeout(5000)
    const errors = []
    tab.on('pageerror', error => errors.push(error.message))
    await tab.route('**/*', async route => {
      const address = route.request().url()
      if (!address.startsWith(base)) return route.abort()
      const path = address.slice(base.length).split('?')[0]
      const file = resolve(root, path || '.', path && !path.endsWith('/') ? '' : 'index.html')
      if (!file.startsWith(root + sep)) return route.abort()
      try {
        await readFile(file)
        await route.fulfill({ path: file })
      } catch {
        errors.push('未找到本地资源 ' + path)
        await route.abort()
      }
    })
    await tab.goto(base)
    await tab.waitForURL(base + 'zh-tw/')
    const languages = Object.keys(config.languages)
    assert.equal(languages.length, 13)
    for (const code of languages) {
      await tab.click('.locale summary')
      const visible = await tab.locator('.locale a:visible').count()
      assert.equal(visible, languages.length, tab.url() + ' 语言选项被隐藏，请检查手机导航样式')
      await tab.click('.locale a[lang="' + code + '"]')
      await tab.locator('html[lang="' + code + '"]').waitFor()
      await tab.goto(base)
      await tab.locator('html[lang="' + code + '"]').waitFor()
      const home = tab.url().split('?')[0]
      for (const page of config.pages) {
        if (page) await tab.goto(home + page + '/')
        assert.equal(await tab.locator('html').getAttribute('lang'), code, tab.url())
        assert.equal(await tab.locator('link[hreflang]').count(), languages.length + 1, tab.url())
        assert.equal(await tab.locator('h1').count(), 1, tab.url())
        assert.ok(await tab.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), tab.url())
      }
    }
    assert.deepEqual(errors, [])
    console.log(config.site, languages.length * config.pages.length, '个页面通过语言和布局检查')
  } finally {
    await browser.close()
  }
}
check().catch(error => { console.error(error); process.exitCode = 1 })
