<template>
  <div class="global-search">
    <!-- 搜索触发按钮 -->
    <el-button class="search-trigger" :icon="Search" circle @click="showSearchDialog = true" />

    <!-- 搜索对话框 -->
    <el-dialog v-model="showSearchDialog" :title="t('search.title')" width="700px" :close-on-click-modal="true"
      :close-on-press-escape="true" class="search-dialog" center :modal="true" :append-to-body="true"
      @opened="focusInput">
      <div class="search-container">
        <!-- 搜索输入框 -->
        <el-input ref="searchInputRef" v-model="searchKeyword" :placeholder="t('search.placeholder')" size="large"
          clearable @keyup.enter="handleSearch">
          <template #prefix>
            <el-icon>
              <Search />
            </el-icon>
          </template>
          <template #append>
            <el-button :icon="Search" @click="handleSearch" />
          </template>
        </el-input>

        <!-- 内容类型筛选 -->
        <div class="type-filter">
          <el-radio-group v-model="searchType" size="small">
            <el-radio-button value="">{{ t('search.types.all') }}</el-radio-button>
            <el-radio-button value="article">{{ t('search.types.article') }}</el-radio-button>
            <el-radio-button value="document">{{ t('search.types.document') }}</el-radio-button>
          </el-radio-group>
        </div>

        <!-- 快速搜索结果预览 -->
        <div v-if="quickResults.length > 0" class="quick-results">
          <div class="quick-results-header">
            <span>{{ t('search.quickResults') }}</span>
            <el-button link type="primary" @click="goToSearchResults">
              {{ t('search.viewAll') }}
            </el-button>
          </div>
          <div class="quick-results-list">
            <div v-for="item in quickResults" :key="`${item.type}-${item.id}`" class="quick-result-item"
              @click="goToDetail(item)">
              <el-icon class="result-icon">
                <Document v-if="item.type === 'article'" />
                <Folder v-else />
              </el-icon>
              <div class="result-content">
                <div class="result-title"><HighlightedText :text="item.title || item.file_name" :keyword="searchKeyword" /></div>
                <div class="result-meta">
                  <el-tag size="small" :type="getTypeTagType(item.type)">
                    {{ t(`search.types.${item.type}`) }}
                  </el-tag>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 无结果提示 -->
        <div v-else-if="searched && !loading" class="no-results">
          <el-empty :description="t('search.noResults')" />
        </div>

        <!-- 加载状态 -->
        <div v-if="loading" class="loading-state">
          <el-icon class="is-loading">
            <Loading />
          </el-icon>
          <span>{{ t('search.searching') }}</span>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { Search, Document, Folder, Loading } from '@element-plus/icons-vue'
import HighlightedText from '@/components/internal/HighlightedText'
import { globalSearch } from '@/services/search'
import { debounce } from 'lodash-es'

const { t } = useI18n()
const router = useRouter()

// 状态
const showSearchDialog = ref(false)
const searchKeyword = ref('')
const searchType = ref('')
const quickResults = ref([])
const loading = ref(false)
const searched = ref(false)
const searchInputRef = ref(null)

// 聚焦输入框
const focusInput = () => {
  setTimeout(() => {
    searchInputRef.value?.focus()
  }, 100)
}

// 防抖搜索
let searchRequest = 0
const debouncedSearch = debounce(async (request) => {
  if (!searchKeyword.value.trim()) {
    quickResults.value = []
    loading.value = false
    searched.value = false
    return
  }

  loading.value = true
  searched.value = true

  try {
    const result = await globalSearch({
      q: searchKeyword.value,
      type: searchType.value || undefined,
      pageSize: 5
    })

    // 合并不同类型的结果
    const results = []
    if (result.articles) {
      results.push(...result.articles.map(item => ({ ...item, type: 'article' })))
    }
    if (result.documents) {
      results.push(...result.documents.map(item => ({ ...item, type: 'document' })))
    }

    if (request === searchRequest) quickResults.value = results.slice(0, 5)
  } catch (error) {
    if (request === searchRequest) quickResults.value = []
  } finally {
    if (request === searchRequest) loading.value = false
  }
}, 300)

// 监听搜索关键词变化
watch([searchKeyword, searchType], () => {
  debouncedSearch(++searchRequest)
})

// 执行搜索
const handleSearch = () => {
  if (!searchKeyword.value.trim()) return
  goToSearchResults()
}

// 跳转到搜索结果页
const goToSearchResults = () => {
  showSearchDialog.value = false
  router.push({
    path: '/community/search',
    query: {
      q: searchKeyword.value,
      type: searchType.value || undefined
    }
  })
}

// 跳转到详情页
const goToDetail = (item) => {
  showSearchDialog.value = false

  switch (item.type) {
    case 'article':
      router.push(`/community/articles/${item.id}`)
      break
    case 'document':
      router.push({ path: '/community/resources', query: { document: item.id, q: item.file_name } })
      break
  }
}

// 获取类型标签样式
const getTypeTagType = (type) => {
  const typeMap = {
    article: '',
    document: 'success'
  }
  return typeMap[type] || 'info'
}

// 重置搜索状态
watch(showSearchDialog, (val) => {
  if (!val) {
    // 关闭对话框时不清空，保留搜索状态
  }
})
</script>

<style lang="scss" scoped>
.global-search {
  display: inline-flex;
  align-items: center;
}

.search-trigger {
  border: none;
  background: transparent;
  color: var(--text-color);
  transition: all 0.3s cubic-bezier(0.22, 1, 0.36, 1);

  &:hover {
    color: var(--primary-color);
    background: rgba(26, 86, 219, 0.1);
    transform: scale(1.05);
  }

  &:active {
    transform: scale(0.95);
  }
}

.search-container {
  .el-input {
    .el-input__wrapper {
      border-radius: 12px;
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
      border: 2px solid transparent;
      transition: all 0.3s ease;

      &:hover {
        box-shadow: 0 6px 16px rgba(0, 0, 0, 0.12);
      }

      &.is-focus {
        border-color: var(--primary-color);
        box-shadow: 0 6px 20px rgba(26, 86, 219, 0.2);
      }
    }

    .el-input__inner {
      font-size: 16px;
      padding: 16px 20px;
      height: auto;
    }
  }

  .type-filter {
    margin-top: 20px;
    display: flex;
    justify-content: center;

    .el-radio-group {
      background: var(--el-fill-color-lighter);
      border-radius: 10px;
      padding: 4px;

      .el-radio-button__inner {
        border: none;
        background: transparent;
        border-radius: 8px;
        padding: 8px 16px;
        transition: all 0.3s ease;

        &:hover {
          background: rgba(var(--primary-color-rgb), 0.1);
        }
      }

      .el-radio-button__original-radio:checked+.el-radio-button__inner {
        background: var(--primary-color);
        color: white;
        box-shadow: 0 2px 8px rgba(26, 86, 219, 0.3);
      }
    }
  }

  .quick-results {
    margin-top: 24px;

    .quick-results-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;
      font-size: 14px;
      color: var(--text-color-secondary);
      font-weight: 500;
    }

    .quick-results-list {
      background: var(--el-fill-color-extra-light);
      border-radius: 12px;
      padding: 8px;

      .quick-result-item {
        display: flex;
        align-items: center;
        padding: 16px;
        border-radius: 10px;
        cursor: pointer;
        transition: all 0.3s cubic-bezier(0.22, 1, 0.36, 1);
        margin-bottom: 4px;

        &:last-child {
          margin-bottom: 0;
        }

        &:hover {
          background: white;
          transform: translateY(-2px);
          box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1);
        }

        .result-icon {
          font-size: 22px;
          color: var(--primary-color);
          margin-right: 16px;
          opacity: 0.8;
        }

        .result-content {
          flex: 1;
          min-width: 0;

          .result-title {
            font-size: 15px;
            color: var(--text-color);
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            font-weight: 500;
            margin-bottom: 6px;

            :deep(mark) {
              background: linear-gradient(135deg, rgba(26, 86, 219, 0.15), rgba(79, 70, 229, 0.15));
              color: var(--primary-color);
              padding: 2px 6px;
              border-radius: 4px;
              font-weight: 600;
            }
          }

          .result-meta {
            .el-tag {
              border-radius: 6px;
              font-size: 12px;
              font-weight: 500;
            }
          }
        }
      }
    }
  }

  .no-results {
    margin-top: 24px;
    text-align: center;
    padding: 40px 20px;

    .el-empty {
      :deep(.el-empty__image) {
        width: 120px;
        height: 120px;
      }

      :deep(.el-empty__description) {
        color: var(--text-color-secondary);
        font-size: 16px;
      }
    }
  }

  .loading-state {
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 40px 20px;
    color: var(--text-color-secondary);
    font-size: 16px;

    .el-icon {
      margin-right: 12px;
      font-size: 20px;
      color: var(--primary-color);
    }
  }
}

:deep(.search-dialog) {
  .el-dialog {
    margin: 0 auto;
    position: fixed;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    border-radius: 16px;
    box-shadow: 0 25px 50px rgba(0, 0, 0, 0.15);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.2);
  }

  .el-dialog__header {
    padding: 24px 24px 16px;
    border-bottom: 1px solid var(--el-border-color-lighter);
    background: linear-gradient(135deg, rgba(26, 86, 219, 0.05), rgba(79, 70, 229, 0.05));
    border-radius: 16px 16px 0 0;

    .el-dialog__title {
      font-size: 20px;
      font-weight: 600;
      color: var(--primary-color);
    }
  }

  .el-dialog__body {
    padding: 24px;
    background: rgba(255, 255, 255, 0.98);
    border-radius: 0 0 16px 16px;
  }

  .el-dialog__headerbtn {
    top: 20px;
    right: 20px;

    .el-dialog__close {
      color: var(--text-color-secondary);
      font-size: 18px;

      &:hover {
        color: var(--primary-color);
      }
    }
  }
}

// 响应式适配
@media (max-width: 768px) {
  :deep(.search-dialog) {
    .el-dialog {
      width: 95% !important;
      margin: 0;
      top: 20%;
      transform: translate(-50%, 0);
    }

    .el-dialog__header {
      padding: 20px 20px 12px;

      .el-dialog__title {
        font-size: 18px;
      }
    }

    .el-dialog__body {
      padding: 20px;
    }
  }

  .search-container {
    .type-filter {
      .el-radio-group {
        width: 100%;
        display: flex;

        .el-radio-button {
          flex: 1;

          .el-radio-button__inner {
            width: 100%;
            text-align: center;
            padding: 6px 8px;
            font-size: 14px;
          }
        }
      }
    }

    .quick-results-list {
      .quick-result-item {
        padding: 12px;

        .result-icon {
          font-size: 20px;
          margin-right: 12px;
        }

        .result-content {
          .result-title {
            font-size: 14px;
          }
        }
      }
    }
  }
}

@media (max-width: 480px) {
  :deep(.search-dialog) {
    .el-dialog {
      width: 98% !important;
      top: 10%;
    }

    .el-dialog__header {
      padding: 16px 16px 10px;

      .el-dialog__title {
        font-size: 16px;
      }
    }

    .el-dialog__body {
      padding: 16px;
    }
  }
}
</style>
