import request from './request'

export const login = (data) => request.post('/auth/login', data)
export const smsLogin = (data) => request.post('/auth/sms-login', data)
export const smsCode = (phone) => request.post('/auth/sms-code', null, { params: { phone } })
export const register = (data) => request.post('/auth/register', data)
export const logout = () => request.post('/auth/logout')
