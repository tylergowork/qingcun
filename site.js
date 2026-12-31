const menu = document.querySelector('.menu')
const closeMenu = () => menu.setAttribute('aria-expanded', 'false')
menu?.addEventListener('click', () =>
  menu.setAttribute('aria-expanded', String(menu.getAttribute('aria-expanded') !== 'true')),
)
document.querySelector('#main-nav')?.addEventListener('click', closeMenu)
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && menu?.getAttribute('aria-expanded') === 'true') {
    closeMenu()
    menu.focus()
  }
})
const film = document.querySelector('#sample')
if (film) {
  const card = document.querySelector('.visual')
  const play = document.querySelector('#bigPlay')
  const link = document.querySelector('#playLink')
  const startLabel = link.querySelector('span').textContent
  const expand = document.querySelector('#expand')
  card.classList.add('enhanced')
  film.controls = false
  play.hidden = false
  const update = () => {
    const playing = !film.paused
    film.controls = !film.ended
    play.hidden = !film.ended
    card.classList.toggle('watching', !film.ended)
    link.querySelector('span').textContent = playing ? link.dataset.pause || '暂停示例' : startLabel
    link.querySelector('path').setAttribute('d', playing ? 'M7 5h3v14H7zM15 5h3v14h-3z' : 'M7 4v16l13-8Z')
  }
  const toggle = async (event) => {
    event.preventDefault()
    if (!film.paused) return film.pause()
    if (innerWidth <= 780) card.scrollIntoView({ block: 'center' })
    try {
      await film.play()
    } catch {
      film.controls = true
      play.hidden = true
    }
  }
  play.addEventListener('click', toggle)
  link.addEventListener('click', toggle)
  film.addEventListener('click', (e) => {
    if (!film.controls) toggle(e)
  })
  for (const event of ['play', 'pause', 'ended']) film.addEventListener(event, update)
  if (film.requestFullscreen) {
    expand.hidden = false
    expand.addEventListener('click', async (e) => {
      film.controls = true
      if (film.paused) toggle(e)
      try {
        await film.requestFullscreen()
      } catch {
        film.controls = true
      }
    })
  }
}
