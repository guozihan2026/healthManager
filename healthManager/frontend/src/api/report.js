import request from './request'
import { toast } from '../utils/toast'

export const getReports = (params) => request.get('/reports', { params })
export const getReport = (id) => request.get('/reports/' + id)
export const archiveReport = (id, archived) => request.put('/reports/' + id + '/archive', { archived })
export const getAssessmentLatest = () => request.get('/assessment/latest', { silent: true })

/** 从 Blob 错误体里解析后端 message（文件缺失时后端返回 JSON 而不是 PDF） */
async function readBlobMessage(blob) {
  try {
    const text = await blob.text()
    const body = JSON.parse(text)
    return body && body.message
  } catch (e) {
    return ''
  }
}

/**
 * 报告 PDF 下载：带 token 以 blob 拉取后触发保存。
 * 先校验 MIME：不是 application/pdf 就说明后端返回的是错误 JSON，
 * 解析出 message 提示用户，绝不把错误 JSON 存成 .pdf。
 */
export async function downloadReport(id, title) {
  let blob
  try {
    blob = await request.get('/reports/' + id + '/download', { responseType: 'blob', silent: true })
  } catch (e) {
    const data = e && e.response && e.response.data
    const msg = data instanceof Blob ? (await readBlobMessage(data)) : (e && e.message)
    toast(msg || '报告文件不存在或已被清理')
    throw e
  }
  if (!blob || !blob.type || blob.type.indexOf('application/pdf') === -1) {
    const msg = (blob instanceof Blob ? await readBlobMessage(blob) : '') || '报告文件不存在或已被清理'
    toast(msg)
    const err = new Error(msg)
    err.handled = true
    throw err
  }
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = (title || '健康报告') + '.pdf'
  a.click()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}
