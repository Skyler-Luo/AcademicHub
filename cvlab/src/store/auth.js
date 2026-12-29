import { defineStore } from 'pinia'
import { apiClient, setToken, removeToken, getToken } from '@/services/api'

const getRefreshToken = () => localStorage.getItem('refreshToken') || sessionStorage.getItem('refreshToken')
let pendingRefresh

export const useAuthStore = defineStore('auth', {
    state: () => ({
        isAuthenticated: false,
        user: null,
        token: getToken(),
        loading: false,
        error: null
    }),

    getters: {
        loggedIn: (state) => !!state.token && !!state.user,
        currentUser: (state) => state.user
    },

    actions: {
        async login(credentials) {
            this.loading = true
            this.error = null
            try {
                // 调用 JWT 认证端点获取 token
                const response = await apiClient.post('/token/', {
                    username: credentials.username,
                    password: credentials.password
                })

                const { access, refresh } = response.data
                const remember = credentials.remember !== false // 默认为 true

                // 保存 token（根据 remember 参数选择存储位置）
                setToken(access, remember)

                // refresh token 也根据 remember 参数存储
                if (remember) {
                    localStorage.setItem('refreshToken', refresh)
                    sessionStorage.removeItem('refreshToken')
                } else {
                    sessionStorage.setItem('refreshToken', refresh)
                    localStorage.removeItem('refreshToken')
                }

                // 更新 store 状态
                this.token = access

                this.user = null
                this.isAuthenticated = false
                try {
                    if (!await this.fetchUser()) return false
                } catch (error) {
                    if (getRefreshToken() === refresh) await this.logout()
                    throw error
                }

                this.isAuthenticated = true
                return true
            } catch (error) {
                const data = error.response?.data
                const nonFieldErrors = Array.isArray(data?.non_field_errors)
                    ? data.non_field_errors[0]
                    : data?.non_field_errors
                const message = data?.detail || data?.error || data?.message || nonFieldErrors || '用户名或密码错误'
                this.error = message
                return false
            } finally {
                this.loading = false
            }
        },

        async fetchUser() {
            const session = getRefreshToken()
            const response = await apiClient.get('/accounts/profile/')
            if (!getToken() || session !== getRefreshToken()) return false
            this.user = response.data
            return true
        },

        async logout() {
            // 清除本地存储
            removeToken()
            localStorage.removeItem('refreshToken')
            sessionStorage.removeItem('refreshToken')

            // 重置状态
            this.token = null
            this.user = null
            this.isAuthenticated = false
        },

        async checkAuth() {
            const session = getRefreshToken()
            try {
                if (!getToken() && !await this.refreshToken()) {
                    if (getToken()) return false
                    this.isAuthenticated = false
                    this.user = null
                    this.token = null
                    return false
                }
                this.token = getToken()
                if (!await this.fetchUser()) return false
                this.isAuthenticated = true
                return true
            } catch (error) {
                if (session === getRefreshToken()) {
                    this.isAuthenticated = false
                    this.user = null
                }
                return false
            }
        },

        async refreshToken() {
            const refresh = getRefreshToken()
            if (!refresh) return false

            // 同一会话的并发请求共用一次刷新，退出登录后丢弃迟到的结果。
            if (pendingRefresh?.token === refresh) return pendingRefresh.promise
            const promise = apiClient.post('/token/refresh/', { refresh })
                .then(({ data }) => {
                    if (getRefreshToken() !== refresh || !data.access) return false
                    setToken(data.access, !!localStorage.getItem('refreshToken'))
                    this.token = data.access
                    return true
                })
                .catch(error => {
                    if ([400, 401].includes(error.response?.status)) {
                        if (getRefreshToken() === refresh) this.logout()
                        return false
                    }
                    throw error
                })
                .finally(() => {
                    if (pendingRefresh?.promise === promise) pendingRefresh = undefined
                })
            pendingRefresh = { token: refresh, promise }
            return promise
        }
    }
})
