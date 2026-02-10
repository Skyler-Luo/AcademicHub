<template>
    <div class="create-article-view">
        <header class="section-header">
            <div class="container">
                <h1>{{ t('community.sections.articles.actions.create') }}</h1>
                <p>{{ t('community.sections.articles.createDescription') || '撰写您的文章，使用Markdown格式支持代码高亮和数学公式' }}</p>
            </div>
        </header>

        <section class="editor-section">
            <div class="container">
                <div class="editor-container">
                    <div class="form-group">
                        <label for="title">{{ t('common.title') }}</label>
                        <el-input id="title" v-model="articleForm.title"
                            :placeholder="t('common.titlePlaceholder') || '输入文章标题...'" maxlength="100"
                            show-word-limit />
                    </div>

                    <div class="form-group">
                        <label for="summary">{{ t('common.summary') }}</label>
                        <el-input id="summary" v-model="articleForm.summary" type="textarea" :rows="3"
                            :placeholder="t('common.summaryPlaceholder') || '简要介绍文章内容...'" maxlength="200"
                            show-word-limit />
                    </div>

                    <div class="form-group editor-wrapper">
                        <label for="content">{{ t('common.content') }}</label>
                        <!-- 这里应该集成一个Markdown编辑器，如v-md-editor，现在先用文本域代替 -->
                        <el-input id="content" v-model="articleForm.content" type="textarea" :rows="15"
                            :placeholder="t('common.contentPlaceholder') || '使用Markdown格式编写您的文章内容...'" />
                        <div class="editor-tips">
                            <p>{{ t('common.markdownSupported') || '支持Markdown语法' }}</p>
                            <el-link type="primary"
                                href="https://github.com/adam-p/markdown-here/wiki/Markdown-Cheatsheet" target="_blank">
                                {{ t('common.markdownGuide') || 'Markdown语法指南' }}
                            </el-link>
                        </div>
                    </div>

                    <div class="form-row">
                        <div class="form-group">
                            <label for="category">{{ t('common.category') }}</label>
                            <el-select id="category" v-model="articleForm.category"
                                :placeholder="t('common.categoryPlaceholder') || '选择分类...'">
                                <el-option v-for="category in categories" :key="category.value" :label="category.label"
                                    :value="category.value" />
                            </el-select>
                        </div>

                        <div class="form-group">
                            <label for="tags">{{ t('common.tags') }}</label>
                            <el-select id="tags" v-model="articleForm.tags" multiple filterable allow-create
                                default-first-option :placeholder="t('common.tagsPlaceholder') || '输入标签，回车确认...'">
                                <el-option v-for="tag in recommendedTags" :key="tag" :label="tag" :value="tag" />
                            </el-select>
                        </div>
                    </div>

                    <div class="form-actions">
                        <el-button @click="goBack">
                            {{ t('common.cancel') }}
                        </el-button>
                        <el-button @click="saveAsDraft" plain>
                            {{ t('common.saveAsDraft') || '保存草稿' }}
                        </el-button>
                        <el-button type="primary" @click="publishArticle" :loading="publishing">
                            {{ t('community.sections.articles.actions.publish') }}
                        </el-button>
                    </div>
                </div>
            </div>
        </section>
    </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getCategories, getTags, createArticle } from '@/services/articles'

const { t } = useI18n()
const router = useRouter()
const publishing = ref(false)
const loading = ref(false)

// 文章表单数据
const articleForm = reactive({
    title: '',
    summary: '',
    content: '',
    category: '',
    tags: []
})

// 分类和标签数据
const categories = ref([])
const availableTags = ref([])

// 获取分类列表
const fetchCategories = async () => {
    try {
        categories.value = await getCategories()
    } catch (error) {
        ElMessage.error('获取分类列表失败')
    }
}

// 获取标签列表
const fetchTags = async () => {
    try {
        availableTags.value = await getTags()
    } catch (error) {
        // 不显示错误，避免影响用户体验，使用默认标签
    }
}

// 推荐标签：只使用从后端获取的真实标签
const recommendedTags = computed(() => {
    // 处理后端返回的标签 - 兼容不同格式
    if (Array.isArray(availableTags.value)) {
        const backendTags = availableTags.value.map(tag => {
            if (typeof tag === 'object' && tag !== null) {
                return tag.name || tag.text || ''
            }
            return tag
        }).filter(tag => tag) // 过滤空标签
        
        // 按字母顺序排序
        return [...new Set(backendTags)].sort()
    }
    
    return []
})

// 返回上一页
const goBack = () => {
    router.back()
}

// 保存为草稿
const saveAsDraft = async () => {
    // 表单验证
    if (!articleForm.title.trim()) {
        ElMessage.error('请输入文章标题')
        return
    }

    if (!articleForm.content.trim()) {
        ElMessage.error('请输入文章内容')
        return
    }

    if (!articleForm.category) {
        ElMessage.error('请选择文章分类')
        return
    }

    publishing.value = true
    try {
        const data = {
            ...articleForm,
            status: 'draft'
        }
        
        const result = await createArticle(data)
        ElMessage.success('草稿已保存')
        // 跳转到编辑页面
        router.replace(`/community/articles/edit/${result.id}`)
    } catch (error) {
        ElMessage.error('保存草稿失败')
    } finally {
        publishing.value = false
    }
}

// 发布文章
const publishArticle = async () => {
    // 表单验证
    if (!articleForm.title.trim()) {
        ElMessage.error('请输入文章标题')
        return
    }

    if (!articleForm.content.trim()) {
        ElMessage.error('请输入文章内容')
        return
    }

    if (!articleForm.category) {
        ElMessage.error('请选择文章分类')
        return
    }

    publishing.value = true
    try {
        const data = {
            ...articleForm,
            status: 'published'
        }
        
        await createArticle(data)
        ElMessage.success('文章已发布')
        
        // 跳转到文章列表页
        router.push('/community/articles')
    } catch (error) {
        ElMessage.error('发布文章失败')
    } finally {
        publishing.value = false
    }
}

// 初始化数据
onMounted(() => {
    loading.value = true
    Promise.all([
        fetchCategories(),
        fetchTags()
    ]).finally(() => {
        loading.value = false
    })
})
</script>

<style lang="scss" scoped>
.create-article-view {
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

.editor-section {
    padding: 40px 0 60px;
}

.editor-container {
    max-width: 800px;
    margin: 0 auto;
    background: white;
    padding: 30px;
    border-radius: 8px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.form-group {
    margin-bottom: 25px;

    label {
        display: block;
        margin-bottom: 8px;
        font-weight: 500;
        color: #333;
    }
}

.form-row {
    display: flex;
    gap: 20px;
    margin-bottom: 25px;

    .form-group {
        flex: 1;
        margin-bottom: 0;
    }
}

.editor-wrapper {
    .editor-tips {
        margin-top: 10px;
        display: flex;
        align-items: center;
        justify-content: space-between;

        p {
            margin: 0;
            color: #666;
            font-size: 0.9rem;
        }
    }
}

.form-actions {
    display: flex;
    justify-content: flex-end;
    gap: 15px;
    margin-top: 40px;
    padding-top: 20px;
    border-top: 1px solid #eee;
}

@media (max-width: 768px) {
    .section-header {
        padding: 40px 0 30px;

        h1 {
            font-size: 1.8rem;
        }

        p {
            font-size: 1rem;
        }
    }

    .editor-section {
        padding: 30px 0;
    }

    .editor-container {
        padding: 20px;
    }

    .form-row {
        flex-direction: column;
        gap: 25px;
    }

    .form-actions {
        flex-direction: column-reverse;

        .el-button {
            width: 100%;
        }
    }
}
</style>
