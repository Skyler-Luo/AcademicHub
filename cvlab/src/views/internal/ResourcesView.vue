<template>
  <div class="resources-view">
    <header class="section-header">
      <div class="container">
        <h1>{{ t('community.sections.resources.title') }}</h1>
        <p>{{ t('community.sections.resources.description') }}</p>
      </div>
    </header>

    <section class="content-section">
      <div class="container">
        <!-- 工具栏 -->
        <div class="toolbar">
          <div class="toolbar-left">
            <el-input v-model="searchQuery" :placeholder="t('common.search') || '搜索资源...'" :prefix-icon="Search"
              clearable class="search-input" @keyup.enter="handleSearch" @clear="handleSearch" />
            <el-select v-model="selectedCategory" :placeholder="t('resources.filterByType') || '按类型筛选'" clearable
              class="type-filter" @change="handleFilterChange">
              <el-option v-for="(info, category) in fileCategories" :key="category" :label="info.label"
                :value="category" />
            </el-select>
          </div>
          <div class="toolbar-right">
            <el-button type="primary" @click="showUploadDialog = true">
              <el-icon>
                <Upload />
              </el-icon>
              {{ t('resources.upload') || '上传资源' }}
            </el-button>
          </div>
        </div>

        <!-- 加载状态 - 骨架屏 -->
        <div v-if="loading" class="loading-container">
          <div class="skeleton-grid">
            <div class="skeleton-resource-card" v-for="i in 6" :key="i">
              <div class="skeleton-icon shimmer"></div>
              <div class="skeleton-content">
                <div class="skeleton-title shimmer"></div>
                <div class="skeleton-text shimmer"></div>
                <div class="skeleton-meta">
                  <div class="skeleton-tag shimmer"></div>
                  <div class="skeleton-info shimmer"></div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 资源列表 -->
        <template v-else>
          <div v-if="documents.length === 0" class="empty-state">
            <el-empty :description="t('resources.noResources') || '暂无资源'">
              <el-button type="primary" @click="showUploadDialog = true">
                {{ t('resources.uploadFirst') || '上传第一个资源' }}
              </el-button>
            </el-empty>
          </div>

          <div v-else class="resources-grid">
            <ResourceCard v-for="doc in documents" :key="doc.id" :document="doc" @download="handleDownload"
              @delete="handleDelete" />
          </div>

          <!-- 分页 -->
          <div v-if="total > pageSize" class="pagination-container">
            <el-pagination :pager-count="5" v-model:current-page="currentPage" :page-size="pageSize" :total="total"
              layout="prev, pager, next" @current-change="handlePageChange" />
          </div>
        </template>
      </div>
    </section>

    <!-- 上传对话框 -->
    <el-dialog v-model="showUploadDialog" :title="t('resources.uploadResource') || '上传资源'" width="500px"
      @close="resetUploadForm">
      <ResourceUploader ref="uploaderRef" @success="handleUploadSuccess" @cancel="showUploadDialog = false" />
    </el-dialog>
  </div>
</template>


<script setup>
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import 'element-plus/es/components/message-box/style/css'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Upload } from '@element-plus/icons-vue'
import ResourceCard from '@/components/internal/ResourceCard.vue'
import ResourceUploader from '@/components/internal/ResourceUploader.vue'
import {
  getDocuments,
  deleteDocument,
  downloadDocument,
  FILE_CATEGORIES,
  getFileName
} from '@/services/documents'

const { t } = useI18n()

const route = useRoute()
const router = useRouter()
const documentId = ref(null)
let requestId = 0

// 状态
const loading = ref(false)
const documents = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(12)
const searchQuery = ref('')
const selectedCategory = ref('')
const showUploadDialog = ref(false)
const uploaderRef = ref(null)

// 文件类型分类选项
const fileCategories = FILE_CATEGORIES

/**
 * 加载文档列表
 */
async function loadDocuments() {
  const request = ++requestId
  loading.value = true
  try {
    // 将分类转换为 MIME 类型列表
    let fileTypes = undefined
    if (selectedCategory.value && fileCategories[selectedCategory.value]) {
      fileTypes = fileCategories[selectedCategory.value].mimeTypes
    }

    const result = await getDocuments({
      page: currentPage.value,
      pageSize: pageSize.value,
      id: documentId.value,
      search: documentId.value ? undefined : searchQuery.value.trim() || undefined,
      fileTypes: fileTypes
    })
    if (request !== requestId) return
    documents.value = result.results
    total.value = result.count
  } catch {
    if (request === requestId) {
      documents.value = []
      total.value = 0
    }
  } finally {
    if (request === requestId) loading.value = false
  }
}

/**
 * 搜索处理
 */
function handleSearch() {
  const q = searchQuery.value.trim() || undefined
  if (documentId.value || q !== route.query.q) {
    router.replace({ path: route.path, query: { q } })
  } else {
    handleFilterChange()
  }
}

/**
 * 筛选变更处理
 */
function handleFilterChange() {
  currentPage.value = 1
  loadDocuments()
}

/**
 * 分页变更处理
 */
function handlePageChange(page) {
  currentPage.value = page
  loadDocuments()
}

/**
 * 下载文档
 */
async function handleDownload(doc) {
  try {
    const filename = getFileName(doc.file)
    await downloadDocument(doc.id, filename)
    ElMessage.success(t('resources.downloadStarted') || '下载已开始')
  } catch (error) {
    ElMessage.error(t(error.response?.status === 404 ? 'resources.fileMissing' : 'resources.downloadFailed'))
  }
}

/**
 * 删除文档
 */
async function handleDelete(doc) {
  try {
    await ElMessageBox.confirm(
      t('resources.confirmDelete') || '确定要删除这个资源吗？',
      t('common.warning') || '警告',
      {
        confirmButtonText: t('common.confirm') || '确定',
        cancelButtonText: t('common.cancel') || '取消',
        type: 'warning'
      }
    )

    await deleteDocument(doc.id)
    ElMessage.success(t('resources.deleteSuccess') || '删除成功')
    if (documents.value.length === 1 && currentPage.value > 1) currentPage.value--
    loadDocuments()
  } catch {
    // 取消确认时无需提示，接口错误由请求拦截器反馈。
  }
}

/**
 * 上传成功处理
 */
function handleUploadSuccess() {
  showUploadDialog.value = false
  ElMessage.success(t('resources.uploadSuccess') || '上传成功')
  handleFilterChange()
}

/**
 * 重置上传表单
 */
function resetUploadForm() {
  if (uploaderRef.value) {
    uploaderRef.value.reset?.()
  }
}

watch(() => route.query, query => {
  searchQuery.value = typeof query.q === 'string' ? query.q : ''
  documentId.value = typeof query.document === 'string' && /^\d+$/.test(query.document) ? query.document : null
  if (documentId.value) selectedCategory.value = ''
  handleFilterChange()
}, { immediate: true })
</script>


<style lang="scss" scoped>
.resources-view {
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

.content-section {
  padding: 40px 0;
}

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  flex-wrap: wrap;
  gap: 16px;

  .toolbar-left {
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
  }

  .search-input {
    width: 280px;
  }

  .type-filter {
    width: 160px;
  }
}

.loading-container {
  padding: 20px 0;

  .skeleton-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 20px;
  }
}

// 骨架屏动画
@keyframes shimmer {
  0% {
    background-position: -200% 0;
  }

  100% {
    background-position: 200% 0;
  }
}

.shimmer {
  background: linear-gradient(90deg, #f0f0f0 25%, #e8e8e8 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: 4px;
}

.skeleton-resource-card {
  display: flex;
  gap: 16px;
  padding: 20px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);

  .skeleton-icon {
    width: 48px;
    height: 48px;
    border-radius: 10px;
    flex-shrink: 0;
  }

  .skeleton-content {
    flex: 1;
    min-width: 0;
  }

  .skeleton-title {
    height: 20px;
    width: 70%;
    margin-bottom: 10px;
  }

  .skeleton-text {
    height: 14px;
    margin-bottom: 12px;
  }

  .skeleton-meta {
    display: flex;
    gap: 12px;
    align-items: center;
  }

  .skeleton-tag {
    height: 20px;
    width: 50px;
    border-radius: 10px;
  }

  .skeleton-info {
    height: 14px;
    width: 80px;
  }
}

.empty-state {
  padding: 60px 0;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.resources-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
}

.pagination-container {
  display: flex;
  justify-content: center;
  margin-top: 32px;
}

@media (max-width: 768px) {
  .section-header {
    padding: 40px 0 30px;
    text-align: center;

    h1 {
      font-size: 1.8rem;
    }

    p {
      font-size: 1rem;
      margin-left: auto;
      margin-right: auto;
    }
  }

  .toolbar {
    flex-direction: column;
    align-items: stretch;

    .toolbar-left {
      flex-direction: column;
    }

    .search-input,
    .type-filter {
      width: 100%;
    }

    .toolbar-right {
      width: 100%;

      .el-button {
        width: 100%;
      }
    }
  }

  .resources-grid {
    grid-template-columns: 1fr;
  }
}
</style>
