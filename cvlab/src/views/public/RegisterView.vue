<template>
    <div class="login-container">
        <div class="bg-decorations">
            <div class="pulse-layer pulse--primary"></div>
            <div class="pulse-layer pulse--secondary"></div>
            <div class="pulse-layer pulse--tertiary"></div>
            <div class="floating-shape shape-1"></div>
            <div class="floating-shape shape-2"></div>
            <div class="floating-shape shape-3"></div>
        </div>

        <div class="content-wrapper">
            <div class="brand-section">
                <div class="brand-content">
                    <h1 class="brand-name">CV LAB</h1>
                    <p class="brand-tagline">计算机视觉与深度学习研究平台</p>

                    <div class="feature-list">
                        <div class="feature-item">
                            <div class="feature-icon">
                                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                    <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5" />
                                </svg>
                            </div>
                            <span>前沿研究成果</span>
                        </div>
                        <div class="feature-item">
                            <div class="feature-icon">
                                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                    <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" />
                                    <circle cx="9" cy="7" r="4" />
                                    <path d="M23 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75" />
                                </svg>
                            </div>
                            <span>学术团队协作</span>
                        </div>
                        <div class="feature-item">
                            <div class="feature-icon">
                                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                    <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
                                    <polyline points="14 2 14 8 20 8" />
                                    <line x1="16" y1="13" x2="8" y2="13" />
                                    <line x1="16" y1="17" x2="8" y2="17" />
                                </svg>
                            </div>
                            <span>知识资源共享</span>
                        </div>
                    </div>
                </div>
            </div>

            <div class="login-section">
                <div class="login-card">
                    <div class="login-header">
                        <h2 class="login-title">{{ $t('register.title') }}</h2>
                        <p class="login-subtitle">{{ $t('register.subtitle') }}</p>
                    </div>

                    <el-form ref="formRef" :model="registerForm" :rules="rules" class="login-form"
                        @submit.prevent="handleRegister">
                        <el-form-item prop="username" class="form-item">
                            <label class="input-label">{{ $t('register.username') }}</label>
                            <el-input v-model="registerForm.username"
                                :placeholder="$t('register.usernamePlaceholder') || '请输入用户名'" :prefix-icon="User"
                                size="large" autocomplete="username" class="custom-input" />
                        </el-form-item>

                        <el-form-item prop="email" class="form-item">
                            <label class="input-label">{{ t('recovery.optionalEmail') }}</label>
                            <el-input v-model.trim="registerForm.email" :placeholder="t('profile.form.emailPlaceholder')"
                                :prefix-icon="Message" size="large" autocomplete="email" class="custom-input" />
                        </el-form-item>

                        <el-form-item prop="password" class="form-item">
                            <label class="input-label">{{ $t('register.password') }}</label>
                            <el-input v-model="registerForm.password"
                                :placeholder="$t('register.passwordPlaceholder') || '请输入密码'" :prefix-icon="Lock"
                                type="password" size="large" show-password autocomplete="new-password"
                                class="custom-input" />
                        </el-form-item>

                        <el-form-item prop="confirmPassword" class="form-item">
                            <label class="input-label">{{ $t('register.confirmPassword') }}</label>
                            <el-input v-model="registerForm.confirmPassword"
                                :placeholder="$t('register.confirmPasswordPlaceholder') || '请再次输入密码'" :prefix-icon="Lock"
                                type="password" size="large" show-password autocomplete="new-password"
                                class="custom-input" />
                        </el-form-item>

                        <el-form-item class="submit-item">
                            <el-button type="primary" :loading="submitting" class="login-btn" native-type="submit">
                                {{ $t('register.signUp') }}
                            </el-button>
                        </el-form-item>
                    </el-form>

                    <div class="login-footer">
                        <p class="signup-hint">
                            {{ $t('register.haveAccount') }}
                            <el-link type="primary" :underline="false" class="signup-link" @click="goToLogin">
                                {{ $t('register.signIn') }}
                            </el-link>
                        </p>
                    </div>
                </div>
            </div>
        </div>

    </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import { Lock, User, Message } from '@element-plus/icons-vue'
import { registerUser } from '@/services/user'

const router = useRouter()
const { t } = useI18n()
const formRef = ref(null)
const submitting = ref(false)

const registerForm = reactive({
    username: '',
    email: '',
    password: '',
    confirmPassword: ''
})

const validateConfirmPassword = (rule, value, callback) => {
    if (!value) {
        callback(new Error('请确认密码'))
        return
    }
    if (value !== registerForm.password) {
        callback(new Error('两次输入的密码不一致'))
        return
    }
    callback()
}

const validatePassword = (rule, value, callback) => {
    if (!value) {
        callback(new Error(t('register.passwordPlaceholder') || '请输入密码'))
        return
    }
    if (value.length < 8) {
        callback(new Error(t('register.passwordMin') || '密码长度应不少于8个字符'))
        return
    }
    if (!/[A-Za-z]/.test(value)) {
        callback(new Error(t('register.passwordAlpha') || '密码必须包含英文字符'))
        return
    }
    callback()
}

const rules = reactive({
    username: [
        { required: true, message: '请输入用户名', trigger: 'blur' },
        { min: 3, max: 20, message: '用户名长度应为3-20个字符', trigger: 'blur' }
    ],
    email: [{ type: 'email', message: t('profile.form.emailInvalid'), trigger: 'blur' }],
    password: [
        { validator: validatePassword, trigger: 'blur' }
    ],
    confirmPassword: [
        { required: true, message: t('register.confirmPasswordPlaceholder') || '请确认密码', trigger: 'blur' },
        { validator: validateConfirmPassword, trigger: 'blur' }
    ]
})

const handleRegister = async () => {
    if (!formRef.value || submitting.value) return

    await formRef.value.validate(async (valid) => {
        if (valid && !submitting.value) {
            submitting.value = true
            try {
                await registerUser({
                    username: registerForm.username,
                    email: registerForm.email,
                    password: registerForm.password
                })
                ElMessage.success(t('register.success') || '注册成功，请登录')
                router.push('/login')
            } catch {
            } finally {
                submitting.value = false
            }
        }
    })
}

const goToLogin = () => {
    router.push('/login')
}
</script>

<style lang="scss" scoped>
$primary-color: #1a56db;
$secondary-color: #4f46e5;
$accent-color: #ff9900;
$text-color: #374151;
$text-light: #6b7280;
$bg-white: #ffffff;
$bg-light: #f9fafb;
$border-color: #e5e7eb;

.login-container {
    position: relative;
    min-height: calc(100vh - 70px);
    display: flex;
    flex-direction: column;
    background: linear-gradient(135deg, #f8fafc 0%, #eef2ff 50%, #fef3e2 100%);
    overflow: hidden;
}

.bg-decorations {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    z-index: 0;
    overflow: hidden;
}

.pulse-layer {
    position: absolute;
    border-radius: 50%;
    filter: blur(60px);
    animation: pulse 12s infinite alternate;

    &.pulse--primary {
        background: radial-gradient(circle, rgba(26, 86, 219, 0.25) 0%, transparent 70%);
        width: 500px;
        height: 500px;
        top: -150px;
        right: -100px;
    }

    &.pulse--secondary {
        background: radial-gradient(circle, rgba(255, 153, 0, 0.2) 0%, transparent 70%);
        width: 400px;
        height: 400px;
        bottom: -100px;
        left: -100px;
        animation-delay: 3s;
    }

    &.pulse--tertiary {
        background: radial-gradient(circle, rgba(79, 70, 229, 0.15) 0%, transparent 70%);
        width: 350px;
        height: 350px;
        top: 40%;
        left: 30%;
        animation-delay: 6s;
    }
}

@keyframes pulse {
    0% {
        transform: scale(0.9);
        opacity: 0.5;
    }

    50% {
        transform: scale(1.1);
        opacity: 0.8;
    }

    100% {
        transform: scale(0.95);
        opacity: 0.6;
    }
}

.floating-shape {
    position: absolute;
    border-radius: 50%;
    animation: float 20s infinite ease-in-out;

    &.shape-1 {
        width: 80px;
        height: 80px;
        background: linear-gradient(135deg, rgba(26, 86, 219, 0.1), rgba(79, 70, 229, 0.1));
        top: 20%;
        left: 10%;
        animation-delay: 0s;
    }

    &.shape-2 {
        width: 60px;
        height: 60px;
        background: linear-gradient(135deg, rgba(255, 153, 0, 0.1), rgba(255, 106, 0, 0.1));
        bottom: 30%;
        right: 15%;
        animation-delay: 5s;
    }

    &.shape-3 {
        width: 100px;
        height: 100px;
        background: linear-gradient(135deg, rgba(79, 70, 229, 0.08), rgba(26, 86, 219, 0.08));
        top: 60%;
        left: 5%;
        animation-delay: 10s;
    }
}

@keyframes float {

    0%,
    100% {
        transform: translateY(0) rotate(0deg);
    }

    25% {
        transform: translateY(-20px) rotate(5deg);
    }

    50% {
        transform: translateY(0) rotate(0deg);
    }

    75% {
        transform: translateY(20px) rotate(-5deg);
    }
}

.content-wrapper {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
    position: relative;
    z-index: 1;
    gap: 80px;
    max-width: 1200px;
    margin: 0 auto;
    width: 100%;

    @media (max-width: 992px) {
        flex-direction: column;
        gap: 30px;
        padding: 20px;
    }
}

.brand-section {
    flex: 1;
    max-width: 480px;

    @media (max-width: 992px) {
        text-align: center;
        max-width: 100%;
    }
}

.brand-content {
    .brand-name {
        font-size: 3rem;
        font-weight: 700;
        background: linear-gradient(135deg, $primary-color, $secondary-color);
        -webkit-background-clip: text;
        background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 12px;
        letter-spacing: 2px;

        @media (max-width: 576px) {
            font-size: 2.2rem;
        }
    }

    .brand-tagline {
        font-size: 1.1rem;
        color: $text-light;
        margin-bottom: 40px;
        line-height: 1.6;

        @media (max-width: 576px) {
            font-size: 1rem;
            margin-bottom: 30px;
        }
    }
}

.feature-list {
    display: flex;
    flex-direction: column;
    gap: 16px;

    @media (max-width: 992px) {
        flex-direction: row;
        justify-content: center;
        flex-wrap: wrap;
        gap: 20px;
    }
}

.feature-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px 16px;
    background: rgba(255, 255, 255, 0.7);
    border-radius: 12px;
    border: 1px solid rgba(26, 86, 219, 0.1);
    transition: all 0.3s ease;

    &:hover {
        background: rgba(255, 255, 255, 0.9);
        transform: translateX(5px);
        box-shadow: 0 4px 15px rgba(26, 86, 219, 0.1);

        @media (max-width: 992px) {
            transform: translateY(-3px);
        }
    }

    .feature-icon {
        width: 24px;
        height: 24px;
        color: $primary-color;
        flex-shrink: 0;

        svg {
            width: 100%;
            height: 100%;
        }
    }

    span {
        font-size: 0.95rem;
        color: $text-color;
        font-weight: 500;
    }

    @media (max-width: 992px) {
        padding: 10px 14px;
    }
}

.login-section {
    flex-shrink: 0;
    width: 100%;
    max-width: 420px;

    @media (max-width: 992px) {
        max-width: 400px;
    }
}

.login-card {
    background: $bg-white;
    border-radius: 20px;
    padding: 40px;
    box-shadow: 0 20px 60px rgba(26, 86, 219, 0.1), 0 1px 3px rgba(0, 0, 0, 0.05);
    border: 1px solid rgba(26, 86, 219, 0.08);

    @media (max-width: 576px) {
        padding: 30px 24px;
        border-radius: 16px;
    }
}

.login-header {
    text-align: center;
    margin-bottom: 32px;

    .login-title {
        font-size: 1.75rem;
        font-weight: 600;
        color: $text-color;
        margin-bottom: 8px;
    }

    .login-subtitle {
        font-size: 0.95rem;
        color: $text-light;
    }
}

.login-form {
    .error-alert {
        margin-bottom: 20px;
    }

    .form-item {
        margin-bottom: 20px;

        .input-label {
            display: block;
            font-size: 0.875rem;
            font-weight: 500;
            color: $text-color;
            margin-bottom: 8px;
        }
    }

    .custom-input {
        :deep(.el-input__wrapper) {
            background: $bg-light;
            border: 1px solid $border-color;
            border-radius: 10px;
            box-shadow: none !important;
            padding: 4px 12px;
            transition: all 0.3s ease;

            &:hover {
                border-color: lighten($primary-color, 20%);
            }

            &.is-focus {
                border-color: $primary-color;
                background: $bg-white;
                box-shadow: 0 0 0 3px rgba(26, 86, 219, 0.1) !important;
            }
        }

        :deep(.el-input__inner) {
            height: 44px;
            color: $text-color;
            font-size: 0.95rem;

            &::placeholder {
                color: #9ca3af;
            }
        }

        :deep(.el-input__prefix) {
            color: $text-light;
        }
    }
}

.submit-item {
    margin-bottom: 0;

    .login-btn {
        width: 100%;
        height: 48px;
        font-size: 1rem;
        font-weight: 600;
        background: linear-gradient(135deg, $primary-color, $secondary-color);
        border: none;
        border-radius: 10px;
        transition: all 0.3s ease;

        &:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(26, 86, 219, 0.3);
        }

        &:active {
            transform: translateY(0);
        }
    }
}

.login-footer {
    margin-top: 24px;
    text-align: center;
    padding-top: 20px;
    border-top: 1px solid $border-color;

    .signup-hint {
        font-size: 0.9rem;
        color: $text-light;
        margin: 0;
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 4px;

        .signup-link {
            color: $primary-color;
            font-weight: 600;
            margin-left: 4px;

            &:hover {
                color: $secondary-color;
            }
        }
    }
}
</style>
