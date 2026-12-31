/**
 * 生成昵称首字文字头像（data URI），用于用户未上传头像时的默认展示。
 * 例：志羽 -> 蓝底白色“志”字圆形头像。
 */
export function makeTextAvatar(name) {
  const text = (name || '志').trim()
  const ch = Array.from(text)[0] || '志'
  const safe = ch.replace(/[<>&"']/g, '')
  const svg =
    `<svg xmlns="http://www.w3.org/2000/svg" width="80" height="80" viewBox="0 0 80 80">` +
    `<rect width="80" height="80" rx="40" fill="#1f5fbf"/>` +
    `<text x="50%" y="50%" dy=".08em" text-anchor="middle" dominant-baseline="central" ` +
    `font-family="PingFang SC,Microsoft YaHei,Noto Sans CJK SC,sans-serif" font-size="38" fill="#ffffff">${safe}</text>` +
    `</svg>`
  return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg)
}
