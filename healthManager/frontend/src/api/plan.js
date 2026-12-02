import request from './request'

export const getMyPlans = () => request.get('/plans/mine')
export const joinPlan = (data) => request.post('/plans', data)
export const getPlanTasks = (planId) => request.get('/plans/' + planId + '/tasks')
export const toggleTask = (taskId) => request.put('/plans/tasks/' + taskId)
export const updatePlanStatus = (planId, status) => request.put('/plans/' + planId + '/status', { status })
export const getPlanEffect = (planId) => request.get('/plans/' + planId + '/effect')
export const getPlanLibrary = () => request.get('/plan-library')
