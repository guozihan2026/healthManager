import request from './request'

export const getSummary = () => request.get('/home/summary')
export const punch = () => request.post('/home/punch')
export const punchStatus = () => request.get('/home/punch/status')
