import { defineStore } from 'pinia'
import { apiClient, setToken, removeToken, getToken } from '@/services/api'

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

                this.user = { username: credentials.username }

                // 获取用户信息
                await this.fetchUser()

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
            try {
                const response = await apiClient.get('/accounts/profile/')
                this.user = response.data
            } catch (error) {
                // 如果获取用户信息失败，使用已有用户名占位
                if (!this.user?.username) {
                    this.user = { username: 'user' }
                }
            }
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
            let token = getToken()

            if (!token) {
                const refreshed = await this.refreshToken()
                if (!refreshed) {
                    this.isAuthenticated = false
                    this.user = null
                    this.token = null
                    return false
                }
                token = getToken()
            }

            if (!token) {
                this.isAuthenticated = false
                this.user = null
                this.token = null
                return false
            }

            this.token = token

            try {
                await this.fetchUser()
                this.isAuthenticated = true
                return true
            } catch (error) {
                this.logout()
                return false
            }
        },

        async refreshToken() {
            // 优先从 localStorage 获取，如果没有则从 sessionStorage 获取
            const refresh = localStorage.getItem('refreshToken') || sessionStorage.getItem('refreshToken')
            if (!refresh) return false

            try {
                const response = await apiClient.post('/token/refresh/', { refresh })
                const { access } = response.data

                // 根据 refresh token 的存储位置决定新 token 的存储位置
                const remember = !!localStorage.getItem('refreshToken')
                setToken(access, remember)
                this.token = access
                return true
            } catch (error) {
                this.logout()
                return false
            }
        }
    }
}) 
