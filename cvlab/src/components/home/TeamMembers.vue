<template>
    <section class="team-section section">

        <div class="container">
            <h2 class="section-title animate-on-scroll">{{ t('home.team.title') }}</h2>
            <div class="team-members">
                <el-row :gutter="30">
                    <el-col v-for="(member, index) in sortedMembers" :key="member.id" :xs="12" :sm="6" :md="6" :lg="6">
                        <div class="member-card animate-on-scroll hover-3d" :class="`delay-${index % 4 * 100}`">
                            <div class="member-avatar">
                                <img :src="member.avatar" :alt="member.name" loading="lazy">
                            </div>
                            <div class="member-info">
                                <h3>{{ member.name }}</h3>
                                <p class="member-title">{{ member.title }}</p>
                                <p class="member-research">{{ t('home.team.research') }}{{ member.research }}</p>
                            </div>
                        </div>
                    </el-col>
                </el-row>
                <div class="view-more-container">
                    <router-link to="/team" class="el-button el-button--text">
                        {{ t('home.team.viewAll') }} <el-icon>
                            <ArrowRight />
                        </el-icon>
                    </router-link>
                </div>
            </div>
        </div>
    </section>
</template>

<script>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { ArrowRight } from '@element-plus/icons-vue'

export default {
    components: {
        ArrowRight
    },
    props: {
        teamMembers: {
            type: Array,
            required: true
        }
    },
    setup(props) {
        const { t } = useI18n()
        const rolePriority = (role) => {
            if (role === 'mentor') return 0
            if (role === 'student') return 1
            if (role === 'alumni') return 2
            return 3
        }
        const byOrder = (a, b) => {
            const ao = typeof a.order === 'number' ? a.order : 0
            const bo = typeof b.order === 'number' ? b.order : 0
            if (ao !== bo) return ao - bo
            return (a.id || 0) - (b.id || 0)
        }
        const sortedMembers = computed(() => {
            const list = Array.isArray(props.teamMembers) ? props.teamMembers.slice() : []
            return list
                .slice()
                .sort((a, b) => {
                    const pa = rolePriority(a.role)
                    const pb = rolePriority(b.role)
                    if (pa !== pb) return pa - pb
                    return byOrder(a, b)
                })
        })

        return {
            t,
            sortedMembers
        }
    }
}
</script>

<style lang="scss" scoped>
// 团队成员样式
.team-section {
    position: relative;
    padding-bottom: 0; // 作为最后一个section，移除底部边距

    &::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: url('data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI1MCIgaGVpZ2h0PSI1MCI+PHBhdGggZD0iTTI1LDAgTDUwLDI1IEwyNSw1MCBMMCwyNSBaIiBmaWxsPSJub25lIiBzdHJva2U9IiMxYTU2ZGIiIHN0cm9rZS13aWR0aD0iMC41IiBzdHJva2Utb3BhY2l0eT0iMC4wNSIvPjwvc3ZnPg==');
        z-index: 0;
        opacity: 0.4;
    }

    // 添加彩色光晕
    &::after {
        content: '';
        position: absolute;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        width: 60%;
        height: 60%;
        background: radial-gradient(ellipse, rgba(79, 70, 229, 0.05) 0%, transparent 70%);
        filter: blur(50px);
        z-index: -1;
    }
}

.team-members {
    margin-bottom: 30px;
}


.member-card {
    margin-bottom: 0;
    margin-bottom: 30px;
    transition: box-shadow 0.25s ease, transform 0.25s ease, border-color 0.25s ease;
    padding: 0;
    background-color: #ffffff;
    border-radius: 14px;
    box-shadow: 0 8px 20px rgba(15, 23, 42, 0.06);
    display: flex;
    flex-direction: column;
    overflow: hidden;

    &:hover {
        box-shadow: 0 18px 36px rgba(15, 23, 42, 0.12);
        transform: translateY(-3px);
        border-color: #c7d2fe;

        .member-avatar img {
            transform: scale(1.03);
        }
    }

    .member-avatar {
        width: 100%;
        height: auto;
        aspect-ratio: 1 / 1;
        overflow: hidden;
        margin: 0;
        border-radius: 0;
        transition: transform 0.3s ease;
        position: relative;

        img {
            width: 100%;
            height: 100%;
            object-fit: contain;
            transition: transform 0.3s ease;
            background: #f8fafc;
        }
    }

    .member-info {
        display: flex;
        flex-direction: column;
        gap: 6px;
        padding: 14px 16px;

        h3 {
            font-size: 1.05rem;
            font-weight: 600;
            margin-bottom: 0;
            color: var(--text-color);
            transition: color 0.4s ease;
        }

        .member-title {
            color: #7c3aed;
            font-weight: 500;
            margin-bottom: 0;
            font-size: 0.9rem;
        }

        .member-research {
            font-size: 0.9rem;
            color: var(--info-color);
            line-height: 1.5;
        }
    }
}

.view-more-container {
    display: flex;
    justify-content: center;
    margin-top: 0;

    .el-button {
        font-weight: 600;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;

        &::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg,
                    rgba(255, 255, 255, 0) 0%,
                    rgba(255, 255, 255, 0.2) 50%,
                    rgba(255, 255, 255, 0) 100%);
            transition: all 0.5s ease;
        }

        &:hover::before {
            left: 100%;
        }
    }
}

@media (max-width: 768px) {
    .member-info h3 {
        font-size: 16px !important;
    }

    .member-info .member-title,
    .member-info .member-research {
        font-size: 12px !important;
    }
}

@media (max-width: 480px) {
    .member-info {
        align-items: center;
    }
}
</style>
