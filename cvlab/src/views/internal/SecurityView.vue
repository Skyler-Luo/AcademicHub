<template>
  <div class="security-view">
    <header class="section-header">
      <div class="container">
        <div class="header-top">
          <el-button text @click="goBack" class="back-btn">
            <el-icon><ArrowLeft /></el-icon>
            {{ t('profile.title') }}
          </el-button>
        </div>
        <h1>{{ t('security.title') }}</h1>
        <p>{{ t('security.description') }}</p>
      </div>
    </header>

    <section class="security-content">
      <div class="container">
        <el-card class="password-card">
          <template #header>
            <div class="card-header">
              <el-icon><Lock /></el-icon>
              <span>{{ t('security.changePassword') }}</span>
            </div>
          </template>
          
          <el-form
            ref="formRef"
            :model="passwordForm"
            :rules="formRules"
            label-width="120px"
            label-position="top"
            class="password-form"
          >
            <el-form-item :label="t('security.form.oldPassword')" prop="old_password">
              <el-input
                v-model="passwordForm.old_password"
                type="password"
                show-password
                :placeholder="t('security.form.oldPasswordPlaceholder')"
              />
            </el-form-item>
            
            <el-form-item :label="t('security.form.newPassword')" prop="new_password">
              <el-input
                v-model="passwordForm.new_password"
                type="password"
                show-password
                :placeholder="t('security.form.newPasswordPlaceholder')"
              />
            </el-form-item>
            
            <el-form-item :label="t('security.form.confirmPassword')" prop="confirm_password">
              <el-input
                v-model="passwordForm.confirm_password"
                type="password"
                show-password
                :placeholder="t('security.form.confirmPasswordPlaceholder')"
              />
            </el-form-item>
            
            <el-form-item>
              <el-button type="primary" @click="handleSubmit" :loading="submitting">
                {{ t('common.save') }}
              </el-button>
              <el-button @click="resetForm">{{ t('common.cancel') }}</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Lock } from '@element-plus/icons-vue'
import { changePassword } from '@/services/user'
import { useAuthStore } from '@/store/auth'

const { t } = useI18n()
const router = useRouter()
const authStore = useAuthStore()

// 状态
const formRef = ref(null)
const submitting = ref(false)

// 表单数据
const passwordForm = reactive({
  old_password: '',
  new_password: '',
  confirm_password: ''
})

// 验证确认密码
const validateConfirmPassword = (rule, value, callback) => {
  if (value !== passwordForm.new_password) {
    callback(new Error(t('security.form.passwordMismatch')))
  } else {
    callback()
  }
}

// 表单验证规则
const formRules = computed(() => ({
  old_password: [
    { required: true, message: t('security.form.oldPasswordRequired'), trigger: 'blur' }
  ],
  new_password: [
    { required: true, message: t('security.form.newPasswordRequired'), trigger: 'blur' },
    { min: 6, message: t('security.form.newPasswordMin'), trigger: 'blur' }
  ],
  confirm_password: [
    { required: true, message: t('security.form.confirmPasswordRequired'), trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}))

// 提交表单
const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (!valid || submitting.value) return
    
    submitting.value = true
    try {
      await changePassword({
        old_password: passwordForm.old_password,
        new_password: passwordForm.new_password
      })
      ElMessage.success(t('security.changeSuccess'))
      // 退出登录，让用户重新登录
      await authStore.logout()
      router.push('/')
    } catch (error) {
    } finally {
      submitting.value = false
    }
  })
}

// 重置表单
const resetForm = () => {
  if (formRef.value) {
    formRef.value.resetFields()
  }
}

// 导航
const goBack = () => router.push('/community/profile')
</script>

<style lang="scss" scoped>
.security-view {
  width: 100%;
}

.section-header {
  background: linear-gradient(120deg, var(--primary-color), var(--secondary-color));
  padding: 50px 0 40px;
  color: white;

  .container {
    text-align: center;
  }

  .header-top {
    margin-bottom: 15px;
    text-align: left;
  }

  .back-btn {
    color: rgba(255, 255, 255, 0.8);
    padding: 0;

    &:hover {
      color: white;
    }
  }

  h1 {
    font-size: 2.2rem;
    margin-bottom: 1rem;
    font-weight: 700;
    text-align: center;
  }

  p {
    font-size: 1.1rem;
    max-width: 800px;
    margin: 0 auto;
    opacity: 0.9;
    text-align: center;
  }
}

.security-content {
  padding: 40px 0;
  max-width: 600px;
  margin: 0 auto;
}

.password-card {
  .card-header {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 1.1rem;
    font-weight: 600;

    .el-icon {
      color: var(--primary-color);
    }
  }

  .password-form {
    max-width: 400px;
  }
}

@media (max-width: 768px) {
  .section-header h1 {
    font-size: 1.6rem;
  }

  .security-content {
    padding: 20px 15px;
  }
}
</style>
