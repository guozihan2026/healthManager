import request from './request'

// 空数据属于正常业务状态，交给页面空态展示，不在首屏连弹错误提示
export const getBpTrend = () => request.get('/analysis/bp-trend', { silent: true })
export const getDiabetesRisk = () => request.get('/analysis/diabetes-risk', { silent: true })
export const getRisks = () => request.get('/analysis/risks', { silent: true })
export const getPortrait = () => request.get('/analysis/portrait', { silent: true })
export const refreshAnalysis = () => request.post('/analysis/refresh')
