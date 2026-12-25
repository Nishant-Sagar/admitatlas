const back = document.getElementById('back')
if (document.referrer && new URL(document.referrer).origin === location.origin && history.length > 1) {
  back.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return
    event.preventDefault()
    history.back()
  })
}
