<template>
  <section class="recovery">
    <h2>{{ t(confirming ? 'recovery.choose' : 'recovery.title') }}</h2>
    <p v-if="!confirming">{{ t('recovery.hint') }}</p>
    <el-alert v-if="notice" :type="enabled ? 'success' : 'info'" :closable="false" :title="notice" show-icon />
    <el-form v-else label-position="top" size="large" @submit.prevent="submit">
      <template v-if="confirming">
        <el-form-item :label="t('security.form.newPassword')">
          <el-input v-model="password" type="password" autocomplete="new-password" required show-password />
        </el-form-item>
        <el-form-item :label="t('security.form.confirmPassword')">
          <el-input v-model="repeat" type="password" autocomplete="new-password" required show-password />
        </el-form-item>
      </template>
      <template v-else>
        <el-form-item :label="t('login.username')">
          <el-input v-model.trim="username" autocomplete="username" required />
        </el-form-item>
        <el-form-item :label="t('profile.form.email')">
          <el-input v-model.trim="email" type="email" autocomplete="email" required />
        </el-form-item>
      </template>
      <el-button native-type="submit" type="primary" :loading="submitting">
        {{ t(confirming ? 'recovery.submit' : 'recovery.send') }}
      </el-button>
    </el-form>
    <router-link v-if="confirming" to="/reset-password">{{ t('recovery.again') }}</router-link>
    <router-link to="/login">{{ t('recovery.login') }}</router-link>
  </section>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import { requestPasswordReset, confirmPasswordReset } from '@/services/user'
import { useAuthStore } from '@/store/auth'

const { t } = useI18n()
const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const confirming = Boolean(route.hash)
const username = ref('')
const email = ref('')
const password = ref('')
const repeat = ref('')
const submitting = ref(false)
const enabled = ref(null)
const notice = computed(() => enabled.value == null ? '' : t(enabled.value ? 'recovery.sent' : 'recovery.disabled'))

async function submit() {
  if (submitting.value) return
  submitting.value = true
  try {
    if (!confirming) {
      const data = await requestPasswordReset({ username: username.value, email: email.value })
      enabled.value = data.enabled
      return
    }

    if (password.value !== repeat.value) return ElMessage.warning(t('security.form.passwordMismatch'))
    const [uid, token] = route.hash.slice(1).split('/')
    if (!uid || !token) return ElMessage.warning(t('recovery.invalid'))
    await confirmPasswordReset({ uid, token, new_password1: password.value, new_password2: repeat.value })
    await auth.logout()
    ElMessage.success(t('recovery.success'))
    await router.replace({ name: 'login' })
  } catch {
    // 由 API 拦截器展示服务端校验信息。
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.recovery h2 { margin: 0 0 18px; color: #1f2937; }
.recovery p { margin: 0 0 20px; color: #4b5563; line-height: 1.6; font-size: 14px; }
.recovery .el-button { width: 100%; }
.recovery a { display: inline-block; margin: 20px 20px 0 0; color: #1a56db; }
</style>
