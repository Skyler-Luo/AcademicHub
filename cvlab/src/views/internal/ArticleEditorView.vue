<template>
    <div class="article-editor-view">
        <header class="section-header">
            <div class="container">
                <div class="header-top">
                    <el-button text @click="goBack" class="back-btn">
                        <el-icon><ArrowLeft /></el-icon>
                        {{ t('community.sections.articles.title') }}
                    </el-button>
                </div>
                <h1>{{ isEdit ? t('articleEditor.editTitle') : t('articleEditor.createTitle') }}</h1>
                <p>{{ t('articleEditor.description') }}</p>
            </div>
        </header>

        <section class="editor-section">
            <div class="container">
                <!-- 加载状态 -->
                <div v-if="loading" class="loading-container">
                    <el-skeleton :rows="10" animated />
                </div>

                <el-form 
                    v-else
                    ref="formRef"
                    :model="articleForm" 
                    :rules="formRules"
                    label-position="top"
                    class="editor-form"
                >
                    <!-- 标题 -->
                    <el-form-item label="标题" prop="title">
                        <el-input 
                            v-model="articleForm.title"
                            placeholder="输入文章标题..."
                            maxlength="100"
                            show-word-limit
                        />
                    </el-form-item>

                    <!-- 摘要 -->
                    <el-form-item label="摘要" prop="summary">
                        <el-input 
                            v-model="articleForm.summary"
                            type="textarea"
                            :rows="3"
                            placeholder="简要介绍文章内容（可选，不填则自动生成）..."
                            maxlength="200"
                            show-word-limit
                        />
                    </el-form-item>

                    <!-- 封面图 -->
                    <el-form-item label="封面图">
                        <div class="cover-upload">
                            <el-upload
                                class="cover-uploader"
                                :http-request="uploadCover"
                                :disabled="busy"
                                :show-file-list="false"
                                :on-success="handleCoverSuccess"
                                :on-error="handleCoverError"
                                :before-upload="beforeCoverUpload"
                                accept="image/*"
                            >
                                <img v-if="coverPreview" :src="coverPreview" class="cover-preview" />
                                <div v-else class="cover-placeholder">
                                    <el-icon :size="40"><Plus /></el-icon>
                                    <span>上传封面图</span>
                                </div>
                            </el-upload>
                            <el-button 
                                v-if="coverPreview" 
                                type="danger" 
                                text 
                                :disabled="busy"
                                @click="removeCover"
                            >
                                移除封面
                            </el-button>
                        </div>
                    </el-form-item>

                    <!-- 分类和标签 -->
                    <div class="form-row">
                        <el-form-item label="分类" prop="category_id" class="form-item-half">
                            <el-select 
                                v-model="articleForm.category_id"
                                :placeholder="authStore.user?.is_superuser ? '选择或创建分类...' : '选择分类...'"
                                clearable
                                filterable
                            >
                                <el-option 
                                    v-for="category in categories" 
                                    :key="category.id" 
                                    :label="category.title"
                                    :value="category.id" 
                                />
                            </el-select>
                            <div v-if="authStore.user?.is_superuser" class="category-actions">
                                <el-button link type="primary" size="small" @click="openCategoryDialog">
                                    <el-icon><Plus /></el-icon>新增分类
                                </el-button>
                            </div>
                        </el-form-item>


                        <el-form-item label="标签" class="form-item-half">
                            <el-select 
                                v-model="articleForm.tags"
                                multiple 
                                filterable 
                                allow-create
                                default-first-option
                                placeholder="输入标签，回车确认..."
                            >
                                <el-option 
                                    v-for="tag in recommendedTags" 
                                    :key="tag" 
                                    :label="tag"
                                    :value="tag" 
                                />
                            </el-select>
                        </el-form-item>
                    </div>

                    <!-- Markdown 编辑器 -->
                    <el-form-item label="正文" prop="body">
                        <MarkdownEditor 
                            v-model="articleForm.body"
                            placeholder="使用 Markdown 格式编写您的文章内容..."
                        />
                    </el-form-item>

                    <!-- 新增分类弹窗 -->
                    <el-dialog
                        v-model="categoryDialogVisible"
                        title="新增分类"
                        width="360px"
                        :close-on-click-modal="false"
                    >
                        <el-input
                            v-model="newCategoryName"
                            placeholder="输入分类名称"
                            maxlength="50"
                            show-word-limit
                        />
                        <template #footer>
                            <el-button @click="categoryDialogVisible = false">取消</el-button>
                            <el-button type="primary" :loading="categoryCreating" @click="handleCreateCategory">
                                确认创建
                            </el-button>
                        </template>
                    </el-dialog>

                    <!-- 操作按钮 -->
                    <div class="form-actions">
                        <el-button @click="goBack">取消</el-button>
                        <el-button 
                            @click="saveAsDraft" 
                            :loading="savingDraft"
                            :disabled="busy"
                        >
                            {{ isPublished ? '转为草稿' : '保存草稿' }}
                        </el-button>
                        <el-button 
                            type="primary" 
                            @click="publishArticle"
                            :loading="publishing"
                            :disabled="busy"
                        >
                            {{ isPublished ? '更新文章' : '发布文章' }}
                        </el-button>
                    </div>
                </el-form>
            </div>
        </section>
    </div>
</template>


<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, ArrowLeft } from '@element-plus/icons-vue'
import MarkdownEditor from '@/components/internal/MarkdownEditor.vue'
import { canEditArticle, getArticle, uploadArticleCover, createArticle, updateArticle, getCategories, getTags, createCategory } from '@/services/articles'
import { useAuthStore } from '@/store/auth'


const { t } = useI18n()
const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

// 返回文章列表
const goBack = () => router.push('/community/articles')

// 判断是编辑还是创建
const articleId = route.params.id
const isEdit = !!articleId

// 状态
const loading = ref(false)
const savingDraft = ref(false)
const publishing = ref(false)
const uploadingCover = ref(false)
const busy = computed(() => loading.value || savingDraft.value || publishing.value || uploadingCover.value)
const formRef = ref(null)
const categories = ref([])
const coverPreview = ref('')
const availableTags = ref([]) // 从后端获取的标签列表

// 分类创建弹窗状态
const categoryDialogVisible = ref(false)
const newCategoryName = ref('')
const categoryCreating = ref(false)


// 表单数据
const articleForm = reactive({
    title: '',
    summary: '',
    body: '',
    category_id: null,
    tags: [],
    cover_image_id: null,
    meta_keywords: '',
    meta_description: '',
    status: 'draft'
})

const isPublished = computed(() => articleForm.status === 'published')

// 表单验证规则
const formRules = {
    title: [
        { required: true, message: '请输入文章标题', trigger: 'blur' },
        { min: 2, max: 100, message: '标题长度在 2 到 100 个字符', trigger: 'blur' }
    ],
    body: [
        { required: true, message: '请输入文章内容', trigger: 'blur' }
    ]
}

// 推荐标签：只使用从后端获取的真实标签
const recommendedTags = computed(() => {
    // 处理后端返回的标签 - 兼容不同格式
    if (Array.isArray(availableTags.value)) {
        // 如果是对象数组，提取 name 或 text 字段；如果是字符串数组，直接使用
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

// 封面与正文保存共用认证和令牌刷新流程。
const uploadCover = async ({ file }) => {
    uploadingCover.value = true
    try {
        return await uploadArticleCover(file)
    } finally {
        uploadingCover.value = false
    }
}

// 获取分类列表
const fetchCategories = async () => {
    try {
        categories.value = await getCategories()
    } catch (error) {
    }
}

// 打开新增分类弹窗
const openCategoryDialog = () => {
    newCategoryName.value = ''
    categoryDialogVisible.value = true
}

// 创建分类
const handleCreateCategory = async () => {
    if (categoryCreating.value) return
    const name = newCategoryName.value.trim()
    if (!name) {
        ElMessage.warning('请输入分类名称')
        return
    }
    categoryCreating.value = true
    try {
        const newCategory = await createCategory({ title: name })
        categories.value = [...categories.value, newCategory]
        articleForm.category_id = newCategory.id
        categoryDialogVisible.value = false
        ElMessage.success('分类已创建')
    } catch (error) {
        ElMessage.error(error.response?.data?.detail || '创建分类失败')
    } finally {
        categoryCreating.value = false
    }
}


// 获取标签列表
const fetchTags = async () => {
    try {
        availableTags.value = await getTags()
    } catch (error) {
    }
}

// 获取文章详情（编辑模式）
const fetchArticle = async () => {
    if (!isEdit) return
    
    loading.value = true
    try {
        const article = await getArticle(articleId, { countView: false })
        if (!canEditArticle(article, authStore.user)) {
            ElMessage.warning('没有编辑这篇文章的权限')
            await router.replace(`/community/articles/${articleId}`)
            return
        }
        articleForm.title = article.title
        articleForm.summary = article.summary || ''
        articleForm.body = article.body || ''
        articleForm.category_id = article.category?.id || null
        articleForm.tags = article.tags || []
        articleForm.cover_image_id = article.cover_image?.id || null
        articleForm.meta_keywords = article.meta_keywords || ''
        articleForm.meta_description = article.meta_description || ''
        articleForm.status = article.status
        
        coverPreview.value = article.cover_image?.image || ''
    } catch (error) {
        ElMessage.error('获取文章详情失败')
        router.push('/community/articles')
    } finally {
        loading.value = false
    }
}

// 封面图上传前验证
const beforeCoverUpload = (file) => {
    const isImage = file.type.startsWith('image/')
    const isLt5M = file.size / 1024 / 1024 < 5

    if (!isImage) {
        ElMessage.error('只能上传图片文件')
        return false
    }
    if (!isLt5M) {
        ElMessage.error('图片大小不能超过 5MB')
        return false
    }
    return true
}

// 封面图上传成功
const handleCoverSuccess = (response) => {
    articleForm.cover_image_id = response.id
    coverPreview.value = response.image
    ElMessage.success('封面图上传成功')
}

// 封面图上传失败
const handleCoverError = () => {
    ElMessage.error('封面图上传失败')
}

// 移除封面图
const removeCover = () => {
    articleForm.cover_image_id = null
    coverPreview.value = ''
}

// 保存为草稿
const saveAsDraft = async () => {
    if (busy.value) return
    savingDraft.value = true
    try {
        if (!articleForm.title.trim() || !articleForm.body.trim()) {
            ElMessage.warning('请填写标题和正文后再保存草稿')
            return
        }
        if (isPublished.value) {
            await ElMessageBox.confirm(
                '转为草稿后，其他读者将无法查看这篇文章。当前修改会一并保存。',
                '将已发布的文章转为草稿？',
                { confirmButtonText: '转为草稿', cancelButtonText: '取消', type: 'warning' }
            )
        }
        const data = {
            ...articleForm,
            status: 'draft'
        }
        if (isEdit) {
            await updateArticle(articleId, data)
            articleForm.status = 'draft'
            ElMessage.success('草稿已保存')
        } else {
            const result = await createArticle(data)
            ElMessage.success('草稿已保存')
            // 跳转到编辑页面
            await router.replace(`/community/articles/edit/${result.id}`)
        }
    } catch (error) {
        if (error.response?.status === 404) ElMessage.error('原文章已不存在，无法保存草稿')
    } finally {
        savingDraft.value = false
    }
}

// 发布文章
const publishArticle = async () => {
    if (busy.value) return
    publishing.value = true
    try {
        const valid = await formRef.value.validate().catch(() => false)
        if (!valid) return
        const data = {
            ...articleForm,
            status: 'published'
        }
        if (isEdit) {
            await updateArticle(articleId, data)
            ElMessage.success(isPublished.value ? '文章已更新' : '文章已发布')
            // 更新后返回文章详情页
            router.push(`/community/articles/${articleId}`)
        } else {
            const result = await createArticle(data)
            ElMessage.success('文章已发布')
            // 新建后跳转到新文章的详情页
            router.push(`/community/articles/${result.id}`)
        }
    } catch (error) {
        if (error.response?.status === 404) ElMessage.error('原文章已不存在，无法更新文章')
    } finally {
        publishing.value = false
    }
}

// 初始化
onMounted(() => {
    fetchCategories()
    fetchTags()
    fetchArticle()
})
</script>

<style lang="scss" scoped>
.article-editor-view {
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

.editor-section {
    padding: 40px 0 60px;
}

.loading-container {
    max-width: 900px;
    margin: 0 auto;
    padding: 30px;
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.editor-form {
    max-width: 900px;
    margin: 0 auto;
    background: white;
    padding: 30px;
    border-radius: 8px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.cover-upload {
    .cover-uploader {
        :deep(.el-upload) {
            border: 1px dashed #d9d9d9;
            border-radius: 8px;
            cursor: pointer;
            position: relative;
            overflow: hidden;
            transition: border-color 0.3s;
            
            &:hover {
                border-color: var(--primary-color);
            }
        }
    }
    
    .cover-preview {
        width: 300px;
        height: 180px;
        object-fit: cover;
        display: block;
    }
    
    .cover-placeholder {
        width: 300px;
        height: 180px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        color: #8c939d;
        gap: 10px;
    }
}

.form-row {
    display: flex;
    gap: 20px;
    
    .form-item-half {
        flex: 1;
        
        :deep(.el-select) {
            width: 100%;
        }

        .category-actions {
            margin-top: 6px;
        }
    }
}

.form-actions {

    display: flex;
    justify-content: flex-end;
    gap: 15px;
    margin-top: 30px;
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

    .editor-form {
        padding: 20px;
    }

    .form-row {
        flex-direction: column;
        gap: 0;
    }
    
    .cover-upload {
        .cover-preview,
        .cover-placeholder {
            width: 100%;
            max-width: 300px;
        }
    }

    .form-actions {
        flex-direction: column-reverse;

        .el-button {
            width: 100%;
        }
    }
}
</style>
