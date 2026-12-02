import request from './request'

export const getTrend = (params) => request.get('/signs/trend', { params })
export const getStats = (params) => request.get('/signs/stats', { params })
export const getCompare = () => request.get('/signs/compare')
export const addSign = (data) => request.post('/signs', data)
export const getDevices = () => request.get('/devices')
export const updateDevice = (id, data) => request.put('/devices/' + id, data)
