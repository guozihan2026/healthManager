/** 手机号脱敏：138****1234 */
export function maskPhone(phone) {
  if (!phone || phone.length < 7) return phone || ''
  return phone.slice(0, 3) + '****' + phone.slice(-4)
}

/** 日期时间：兼容 2026-12-02T09:21:38 / 2026-12-02 09:21:38 → 2026-12-02 09:21 */
export function fmtDateTime(value) {
  if (!value) return ''
  return String(value).replace('T', ' ').slice(0, 16)
}

/** 仅日期：2026-12-02 */
export function fmtDate(value) {
  if (!value) return ''
  return String(value).replace('T', ' ').slice(0, 10)
}

/** 体征类型元数据（与后端 RANGE/UNIT 对齐） */
export const SIGN_META = {
  heart: { name: '心率', unit: '次/分', color: '#ff4d4f' },
  bp: { name: '血压', unit: 'mmHg', color: '#1668ed' },
  glucose: { name: '血糖', unit: 'mmol/L', color: '#fa8c16' },
  weight: { name: '体重', unit: 'kg', color: '#13c2c2' },
  spo2: { name: '血氧', unit: '%', color: '#722ed1' },
  sleep: { name: '睡眠', unit: '小时', color: '#722ed1' },
  steps: { name: '步数', unit: '步', color: '#52c41a' }
}
