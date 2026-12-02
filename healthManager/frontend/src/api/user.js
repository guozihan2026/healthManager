import request from './request'

export const getProfile = () => request.get('/user/profile')
export const updateProfile = (data) => request.put('/user/profile', data)
export const getPreferences = () => request.get('/user/preferences')
export const savePreferences = (data) => request.put('/user/preferences', data)
export const saveTheme = (theme) => request.put('/user/theme', { theme })
export const getAchievements = () => request.get('/user/achievements')
