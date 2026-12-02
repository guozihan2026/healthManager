import request from './request'

// 空数据/筛选无结果属于正常状态，由页面空态展示
export const getMessages = (type, read) => request.get('/messages', { params: { type, read }, silent: true })
export const getUnreadCount = () => request.get('/messages/unread-count', { silent: true })
export const markRead = (id) => request.put('/messages/' + id + '/read')
export const readAll = () => request.put('/messages/read-all')
