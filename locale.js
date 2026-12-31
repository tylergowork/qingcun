(() => {
  const { base, default: fallback } = document.currentScript.dataset
  const languages = new Map(Array.from(document.querySelectorAll('link[hreflang]:not([hreflang="x-default"])'), el => [el.hreflang, new URL(el.href).pathname]))
  const key = base + 'language'
  const current = document.documentElement.lang
  const browserLocale = tag => {
    const short = tag.toLowerCase().split('-')[0]
    if (short === 'zh') return /-(hant|tw|hk|mo)(-|$)/i.test(tag) ? 'zh-TW' : 'zh-CN'
    if (short === 'pt') return 'pt-BR'
    return short === 'in' ? 'id' : short
  }
  let saved
  try { saved = localStorage.getItem(key) } catch {}
  const url = new URL(location.href)
  // 用户直接分享的子页面及带语言前缀的网址优先于自动匹配。
  if (location.pathname === base && !url.searchParams.has('lang')) {
    const best = languages.has(saved) ? saved : (navigator.languages || [navigator.language]).map(browserLocale).find(code => languages.has(code)) || 'en'
    if (best !== current) {
      url.pathname = languages.get(best)
      location.replace(url)
      return
    }
  }
  addEventListener('DOMContentLoaded', () => {
    const menu = document.querySelector('details.locale')
    const trigger = menu.querySelector('summary')
    const update = () => {
      for (const item of menu.querySelectorAll('a')) {
        const dest = new URL(languages.get(item.lang), location.origin)
        dest.hash = location.hash
        if (item.lang === fallback && dest.pathname === base) dest.searchParams.set('lang', fallback)
        item.href = dest.href
      }
    }
    update()
    addEventListener('hashchange', update)
    menu.addEventListener('click', event => {
      const item = event.target.closest('a')
      if (!item || event.metaKey || event.ctrlKey || event.shiftKey) return
      try { localStorage.setItem(key, item.lang) } catch {}
      menu.open = false
      if (item.lang === current) event.preventDefault()
    })
    document.addEventListener('click', e => {
      if (!menu.contains(e.target)) menu.open = false
    })
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && menu.open) {
        menu.open = false
        trigger.focus()
      }
    })
    window.addEventListener('pageshow', () => { menu.open = false })
  })
})()
