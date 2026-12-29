<template>
  <div class="profile-view">
    <header class="section-header">
      <div class="container">
        <h1>{{ t('profile.title') }}</h1>
        <p>{{ t('profile.description') }}</p>
      </div>
    </header>

    <section class="profile-content">
      <div class="container">
        <el-row :gutter="24">
          <!-- 左侧：个人信息卡片 -->
          <el-col :xs="24" :sm="24" :md="8" :lg="8">
            <el-card class="profile-card" v-loading="loading">
              <div class="avatar-section">
                <el-upload class="avatar-uploader" :show-file-list="false" :before-upload="beforeAvatarUpload"
                  :http-request="handleAvatarUpload" accept="image/*">
                  <el-avatar :size="120" :src="avatarUrl" class="user-avatar">
                    {{ userInitial }}
                  </el-avatar>
                  <div class="avatar-overlay">
                    <el-icon>
                      <Camera />
                    </el-icon>
                    <span>{{ t('profile.changeAvatar') }}</span>
                  </div>
                </el-upload>
              </div>
              <div class="user-info">
                <h2>{{ userProfile.username }}</h2>
                <p class="user-email">{{ userProfile.email || t('profile.noEmail') }}</p>
                <p class="user-bio">{{ userProfile.bio || t('profile.noBio') }}</p>
              </div>
              <div class="user-meta">
                <div class="meta-item">
                  <el-icon>
                    <School />
                  </el-icon>
                  <span>{{ userProfile.school_name || t('profile.noSchool') }}</span>
                </div>
                <div class="meta-item">
                  <el-icon>
                    <Reading />
                  </el-icon>
                  <span>{{ userProfile.major || t('profile.noMajor') }}</span>
                </div>
                <div class="meta-item">
                  <el-icon>
                    <Calendar />
                  </el-icon>
                  <span>{{ t('profile.joinedAt') }}: {{ formatDate(userProfile.date_joined) }}</span>
                </div>
              </div>
            </el-card>

            <!-- 统计卡片 -->
            <el-card class="stats-card">
              <div class="stats-grid">
                <div class="stat-item" @click="goToMyArticles">
                  <div class="stat-value">{{ stats.articleCount }}</div>
                  <div class="stat-label">{{ t('profile.stats.articles') }}</div>
                </div>
                <div class="stat-item" @click="goToFavorites">
                  <div class="stat-value">{{ stats.favoriteCount }}</div>
                  <div class="stat-label">{{ t('profile.stats.favorites') }}</div>
                </div>
              </div>
            </el-card>
          </el-col>

          <!-- 右侧：编辑表单 -->
          <el-col :xs="24" :sm="24" :md="16" :lg="16">
            <el-card class="edit-card">
              <template #header>
                <div class="card-header">
                  <span>{{ t('profile.editInfo') }}</span>
                </div>
              </template>
              <el-form ref="formRef" :model="editForm" :rules="formRules" label-width="100px" label-position="top">
                <el-row :gutter="20">
                  <el-col :span="12">
                    <el-form-item :label="t('profile.form.firstName')" prop="first_name">
                      <el-input v-model="editForm.first_name" :placeholder="t('profile.form.firstNamePlaceholder')" />
                    </el-form-item>
                  </el-col>
                  <el-col :span="12">
                    <el-form-item :label="t('profile.form.lastName')" prop="last_name">
                      <el-input v-model="editForm.last_name" :placeholder="t('profile.form.lastNamePlaceholder')" />
                    </el-form-item>
                  </el-col>
                </el-row>
                <el-form-item :label="t('profile.form.email')" prop="email">
                  <el-input v-model="editForm.email" :placeholder="t('profile.form.emailPlaceholder')" />
                </el-form-item>
                <el-form-item :label="t('profile.form.school')" prop="school_name">
                  <el-input v-model="editForm.school_name" :placeholder="t('profile.form.schoolPlaceholder')" />
                </el-form-item>
                <el-form-item :label="t('profile.form.major')" prop="major">
                  <el-input v-model="editForm.major" :placeholder="t('profile.form.majorPlaceholder')" />
                </el-form-item>
                <el-form-item :label="t('profile.form.bio')" prop="bio">
                  <el-input v-model="editForm.bio" type="textarea" :rows="4"
                    :placeholder="t('profile.form.bioPlaceholder')" />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="handleSave" :loading="saving" :disabled="!isDirty">
                    {{ t('common.save') }}
                  </el-button>
                  <el-button @click="handleCancel" :disabled="!isDirty">{{ t('common.cancel') }}</el-button>
                </el-form-item>
              </el-form>
            </el-card>

            <!-- 个人数据分析 -->
            <PersonalAnalytics />

            <!-- 快捷入口 -->
            <el-card class="quick-links-card">
              <template #header>
                <div class="card-header">
                  <span>{{ t('profile.quickLinks') }}</span>
                </div>
              </template>
              <div class="quick-links">
                <div class="link-item" @click="goToMyArticles">
                  <el-icon :size="24">
                    <Document />
                  </el-icon>
                  <span>{{ t('profile.links.myArticles') }}</span>
                </div>
                <div class="link-item" @click="goToFavorites">
                  <el-icon :size="24">
                    <Star />
                  </el-icon>
                  <span>{{ t('profile.links.myFavorites') }}</span>
                </div>
                <div class="link-item" @click="goToNotifications">
                  <el-icon :size="24">
                    <Bell />
                  </el-icon>
                  <span>{{ t('profile.links.notifications') }}</span>
                </div>
                <div class="link-item" @click="goToSecurity">
                  <el-icon :size="24">
                    <Lock />
                  </el-icon>
                  <span>{{ t('profile.links.security') }}</span>
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/store/auth'
import { ElMessage } from 'element-plus'
import { Camera, School, Reading, Calendar, Document, Star, Bell, Lock } from '@element-plus/icons-vue'
import PersonalAnalytics from '@/components/internal/PersonalAnalytics.vue'
import { getProfile, updateProfile, uploadAvatar, getUserStats } from '@/services/user'

const { t } = useI18n()
const router = useRouter()
const authStore = useAuthStore()

function syncProfile(data) {
  if (!authStore.user || data.id !== authStore.user.id) return
  userProfile.value = { ...userProfile.value, ...data }
  Object.assign(authStore.user, data)
}

// 状态
const loading = ref(false)
const saving = ref(false)
const formRef = ref(null)
const userProfile = ref({})
const stats = ref({ articleCount: 0, favoriteCount: 0 })
const originalForm = ref({
  first_name: '',
  last_name: '',
  email: '',
  school_name: '',
  major: '',
  bio: ''
})

// 编辑表单
const editForm = reactive({
  first_name: '',
  last_name: '',
  email: '',
  school_name: '',
  major: '',
  bio: ''
})

const normalizeValue = (value) => (value || '').trim()
const buildComparableForm = (form) => ({
  first_name: normalizeValue(form.first_name),
  last_name: normalizeValue(form.last_name),
  email: normalizeValue(form.email),
  school_name: normalizeValue(form.school_name),
  major: normalizeValue(form.major),
  bio: normalizeValue(form.bio)
})

const isDirty = computed(() => {
  const current = buildComparableForm(editForm)
  const original = buildComparableForm(originalForm.value || {})
  return JSON.stringify(current) !== JSON.stringify(original)
})

// 表单验证规则
const formRules = computed(() => ({
  first_name: [
    { min: 1, message: t('profile.form.firstNameMin'), trigger: 'blur' },
    { max: 50, message: t('profile.form.nameMax'), trigger: 'blur' }
  ],
  last_name: [
    { min: 1, message: t('profile.form.lastNameMin'), trigger: 'blur' },
    { max: 50, message: t('profile.form.nameMax'), trigger: 'blur' }
  ],
  email: [
    { type: 'email', message: t('profile.form.emailInvalid'), trigger: 'blur' }
  ],
  school_name: [
    { max: 255, message: t('profile.form.schoolMax'), trigger: 'blur' }
  ],
  major: [
    { max: 255, message: t('profile.form.majorMax'), trigger: 'blur' }
  ],
  bio: [
    { max: 1000, message: t('profile.form.bioMax'), trigger: 'blur' }
  ]
}))

// 计算头像 URL
const avatarUrl = computed(() => {
  return userProfile.value.avatar || ''
})

const userInitial = computed(() => {
  const name = userProfile.value.username || ''
  return (name.charAt(0) || 'U').toUpperCase()
})

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN', { year: 'numeric', month: 'long', day: 'numeric' })
}

// 获取用户信息
const fetchProfile = async () => {
  loading.value = true
  try {
    const data = await getProfile()
    userProfile.value = data
    // 填充编辑表单
    Object.assign(editForm, {
      first_name: data.first_name || '',
      last_name: data.last_name || '',
      email: data.email || '',
      school_name: data.school_name || '',
      major: data.major || '',
      bio: data.bio || ''
    })
    originalForm.value = buildComparableForm(editForm)
  } catch (error) {
  } finally {
    loading.value = false
  }
}

// 获取统计数据
const fetchStats = async () => {
  try {
    const data = await getUserStats()
    stats.value = data
  } catch (error) {
  }
}

// 头像上传前验证
const beforeAvatarUpload = (file) => {
  const isImage = file.type.startsWith('image/')
  const isLt2M = file.size / 1024 / 1024 < 2

  if (!isImage) {
    ElMessage.error(t('profile.avatarTypeError'))
    return false
  }
  if (!isLt2M) {
    ElMessage.error(t('profile.avatarSizeError'))
    return false
  }
  return true
}

// 处理头像上传
const handleAvatarUpload = async ({ file }) => {
  try {
    const data = await uploadAvatar(userProfile.value.username, file)
    syncProfile({ id: data.id, avatar: data.avatar })
    ElMessage.success(t('profile.avatarSuccess'))
  } catch (error) {
    ElMessage.error(t('profile.avatarError'))
  }
}

// 保存个人信息
const handleSave = async () => {
  if (!formRef.value) return
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  const payload = {
    first_name: (editForm.first_name || '').trim(),
    last_name: (editForm.last_name || '').trim(),
    email: (editForm.email || '').trim(),
    school_name: (editForm.school_name || '').trim(),
    major: (editForm.major || '').trim(),
    bio: (editForm.bio || '').trim()
  }

  saving.value = true
  try {
    const data = await updateProfile(userProfile.value.username, payload)
    syncProfile(data)
    Object.assign(editForm, payload)
    originalForm.value = buildComparableForm(payload)
    ElMessage.success(t('profile.saveSuccess'))
  } catch (error) {
    ElMessage.error(t('profile.saveFailed'))
  } finally {
    saving.value = false
  }
}

// 重置表单
const resetForm = () => {
  Object.assign(editForm, {
    first_name: originalForm.value.first_name || '',
    last_name: originalForm.value.last_name || '',
    email: originalForm.value.email || '',
    school_name: originalForm.value.school_name || '',
    major: originalForm.value.major || '',
    bio: originalForm.value.bio || ''
  })
}

const handleCancel = () => {
  if (!isDirty.value) return
  resetForm()
  formRef.value?.clearValidate()
  ElMessage.success(t('profile.form.resetSuccess'))
}

// 导航方法
const goToMyArticles = () => router.push('/community/profile/articles')
const goToFavorites = () => router.push('/community/profile/favorites')
const goToNotifications = () => router.push('/community/profile/notifications')
const goToSecurity = () => router.push('/community/profile/security')

// 初始化
onMounted(() => {
  fetchProfile()
  fetchStats()
})
</script>

<style lang="scss" scoped>
.profile-view {
  width: 100%;
}

.section-header {
  background: linear-gradient(120deg, var(--primary-color), var(--secondary-color));
  padding: 50px 0 40px;
  color: white;

  .container {
    text-align: center;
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

.profile-content {
  padding: 40px 0;
  background-color: var(--internal-bg-color);
}

.profile-card {
  text-align: center;
  margin-bottom: 20px;

  .avatar-section {
    position: relative;
    display: inline-block;
    margin-bottom: 20px;

    .avatar-uploader {
      cursor: pointer;
      position: relative;

      &:hover .avatar-overlay {
        opacity: 1;
      }
    }

    .user-avatar {
      border: 4px solid #f0f0f0;
    }

    .avatar-overlay {
      position: absolute;
      top: 0;
      left: 0;
      width: 120px;
      height: 120px;
      background: rgba(0, 0, 0, 0.5);
      border-radius: 50%;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      color: white;
      opacity: 0;
      transition: opacity 0.3s;

      span {
        font-size: 12px;
        margin-top: 4px;
      }
    }
  }

  .user-info {
    h2 {
      font-size: 1.5rem;
      margin-bottom: 8px;
      color: #333;
    }

    .user-email {
      color: #666;
      font-size: 14px;
      margin-bottom: 12px;
    }

    .user-bio {
      color: #888;
      font-size: 14px;
      line-height: 1.6;
      padding: 0 20px;
    }
  }

  .user-meta {
    margin-top: 20px;
    padding-top: 20px;
    border-top: 1px solid #f0f0f0;

    .meta-item {
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      color: #666;
      font-size: 14px;
      margin-bottom: 10px;

      .el-icon {
        color: var(--primary-color);
      }
    }
  }
}

.stats-card {
  margin-bottom: 20px;

  .stats-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 20px;

    .stat-item {
      text-align: center;
      padding: 15px;
      cursor: pointer;
      border-radius: 8px;
      transition: background-color 0.3s;

      &:hover {
        background-color: #f5f7fa;
      }

      .stat-value {
        font-size: 2rem;
        font-weight: 700;
        color: var(--primary-color);
      }

      .stat-label {
        font-size: 14px;
        color: #666;
        margin-top: 5px;
      }
    }
  }
}

.edit-card {
  margin-bottom: 20px;

  .card-header {
    font-size: 1.1rem;
    font-weight: 600;
  }
}

.quick-links-card {
  .card-header {
    font-size: 1.1rem;
    font-weight: 600;
  }

  .quick-links {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 15px;

    .link-item {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 15px;
      border-radius: 8px;
      background: #f5f7fa;
      cursor: pointer;
      transition: all 0.3s;

      &:hover {
        background: var(--primary-color);
        color: white;

        .el-icon {
          color: white;
        }
      }

      .el-icon {
        color: var(--primary-color);
        transition: color 0.3s;
      }

      span {
        font-size: 14px;
        font-weight: 500;
      }
    }
  }
}

@media (max-width: 768px) {
  .section-header {
    padding: 40px 0 30px;
    text-align: center;

    h1 {
      font-size: 1.8rem;
    }

    p {
      margin: 0 auto;
    }
  }

  .profile-content {
    padding: 20px 0;
  }

  .quick-links {
    grid-template-columns: 1fr !important;
  }
}
</style>
