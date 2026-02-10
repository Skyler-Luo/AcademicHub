<template>
    <div class="project-card" @click="$emit('click')">
        <div class="card-cover" v-if="project.cover_image">
            <img :src="project.cover_image" :alt="project.title" />
            <el-tag 
                class="status-tag" 
                :type="statusTagType" 
                effect="dark"
                size="small"
            >
                {{ project.status_display }}
            </el-tag>
        </div>
        <div class="card-cover placeholder" v-else>
            <el-icon :size="48"><Folder /></el-icon>
            <el-tag 
                class="status-tag" 
                :type="statusTagType" 
                effect="dark"
                size="small"
            >
                {{ project.status_display }}
            </el-tag>
        </div>

        <div class="card-body">
            <h3 class="project-title">{{ project.title }}</h3>
            <p class="project-description">{{ project.description }}</p>

            <div class="project-meta">
                <div class="meta-item">
                    <el-icon><Calendar /></el-icon>
                    <span>{{ formatDateRange }}</span>
                </div>
                <div class="meta-item" v-if="project.repository_url">
                    <el-icon><Link /></el-icon>
                    <span>{{ t('projects.hasRepo') || '有代码仓库' }}</span>
                </div>
            </div>
        </div>

        <div class="card-footer">
            <div class="members-preview">
                <el-avatar 
                    v-for="(member, index) in displayMembers" 
                    :key="member.id"
                    :src="member.avatar"
                    :size="28"
                    :style="{ marginLeft: index > 0 ? '-8px' : '0', zIndex: displayMembers.length - index }"
                >
                    {{ member.username?.charAt(0)?.toUpperCase() }}
                </el-avatar>
                <span v-if="extraMemberCount > 0" class="extra-count">
                    +{{ extraMemberCount }}
                </span>
            </div>
            <span class="member-count">
                <el-icon><User /></el-icon>
                {{ project.member_count || 0 }} {{ t('projects.members') || '成员' }}
            </span>
        </div>
    </div>
</template>


<script setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { Folder, Calendar, Link, User } from '@element-plus/icons-vue'

const { t } = useI18n()

const props = defineProps({
    project: {
        type: Object,
        required: true
    }
})

defineEmits(['click'])

// 状态标签类型
const statusTagType = computed(() => {
    const statusMap = {
        'planning': 'info',
        'active': 'success',
        'completed': '',
        'paused': 'warning'
    }
    return statusMap[props.project.status] || 'info'
})

// 格式化日期范围
const formatDateRange = computed(() => {
    const start = props.project.start_date
    const end = props.project.end_date
    
    if (!start) return ''
    
    const formatDate = (dateStr) => {
        const date = new Date(dateStr)
        return `${date.getFullYear()}/${String(date.getMonth() + 1).padStart(2, '0')}`
    }
    
    if (end) {
        return `${formatDate(start)} - ${formatDate(end)}`
    }
    return `${formatDate(start)} - ${t('projects.ongoing') || '进行中'}`
})

// 显示的成员（最多5个）
const displayMembers = computed(() => {
    return props.project.members_preview || []
})

// 额外成员数量
const extraMemberCount = computed(() => {
    const total = props.project.member_count || 0
    const displayed = displayMembers.value.length
    return Math.max(0, total - displayed)
})
</script>

<style lang="scss" scoped>
.project-card {
    background: white;
    border-radius: 12px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
    overflow: hidden;
    cursor: pointer;
    transition: all 0.3s ease;
    display: flex;
    flex-direction: column;

    &:hover {
        box-shadow: 0 6px 24px rgba(0, 0, 0, 0.12);
        transform: translateY(-4px);
    }

    .card-cover {
        position: relative;
        height: 160px;
        overflow: hidden;

        img {
            width: 100%;
            height: 100%;
            object-fit: cover;
        }

        &.placeholder {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            color: rgba(255, 255, 255, 0.8);
        }

        .status-tag {
            position: absolute;
            top: 12px;
            right: 12px;
        }
    }

    .card-body {
        flex: 1;
        padding: 16px;

        .project-title {
            font-size: 16px;
            font-weight: 600;
            color: #303133;
            margin: 0 0 8px 0;
            line-height: 1.4;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
        }

        .project-description {
            font-size: 13px;
            color: #606266;
            margin: 0 0 12px 0;
            line-height: 1.6;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
        }

        .project-meta {
            display: flex;
            flex-wrap: wrap;
            gap: 12px;
            font-size: 12px;
            color: #909399;

            .meta-item {
                display: flex;
                align-items: center;
                gap: 4px;

                .el-icon {
                    font-size: 14px;
                }
            }
        }
    }

    .card-footer {
        padding: 12px 16px;
        border-top: 1px solid #ebeef5;
        display: flex;
        justify-content: space-between;
        align-items: center;

        .members-preview {
            display: flex;
            align-items: center;

            .el-avatar {
                border: 2px solid white;
                box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
            }

            .extra-count {
                margin-left: 4px;
                font-size: 12px;
                color: #909399;
                background: #f0f2f5;
                padding: 2px 8px;
                border-radius: 10px;
            }
        }

        .member-count {
            display: flex;
            align-items: center;
            gap: 4px;
            font-size: 12px;
            color: #909399;

            .el-icon {
                font-size: 14px;
            }
        }
    }
}

@media (max-width: 480px) {
    .project-card {
        .card-cover {
            height: 140px;
        }

        .card-body {
            padding: 12px;

            .project-title {
                font-size: 15px;
            }

            .project-description {
                font-size: 12px;
            }
        }

        .card-footer {
            padding: 10px 12px;
        }
    }
}
</style>
