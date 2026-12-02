let container = null

/** 轻量 toast 提示，替代原型中的 alert */
export function toast(msg, duration = 2500) {
  if (!container) {
    container = document.createElement('div')
    container.style.cssText = 'position:fixed;top:24px;left:50%;transform:translateX(-50%);z-index:9999;display:flex;flex-direction:column;gap:8px;align-items:center;'
    document.body.appendChild(container)
  }
  const el = document.createElement('div')
  el.textContent = msg
  el.style.cssText = 'background:rgba(17,24,39,.92);color:#fff;padding:10px 20px;border-radius:10px;font-size:14px;box-shadow:0 8px 24px rgba(0,0,0,.18);animation:hm-toast-in .2s ease;'
  container.appendChild(el)
  setTimeout(() => {
    el.style.opacity = '0'
    el.style.transition = 'opacity .3s'
    setTimeout(() => el.remove(), 320)
  }, duration)
}
