<template>
    <div class="team-page">
        <!-- 页面头部 -->
        <TeamHeader :title="t('team.title')" :description="t('team.description')" />

        <!-- 团队分类导航 -->
        <TeamNavigation :categories="teamCategories" :active-category="activeCategory"
            @update:active-category="activeCategory = $event" @category-change="handleCategoryChange" />

        <div class="team-content">
            <!-- 导师团队 -->
            <transition name="fade-slide" mode="out-in">
                <TeamSection v-if="activeCategory === 'mentors' || activeCategory === 'all'"
                    :title="t('team.mentors.title')" :description="t('team.mentors.description')"
                    section-class="mentors-section" grid-class="mentors-grid">
                    <TeamMemberCard v-for="member in mentorMembers" :key="member.id" :member="member"
                        card-type="mentor-card animate-on-scroll" />
                </TeamSection>
            </transition>

            <!-- 学生团队 -->
            <transition name="fade-slide" mode="out-in">
                <TeamSection v-if="activeCategory === 'students' || activeCategory === 'all'"
                    :title="t('team.students.title')" :description="t('team.students.description')"
                    section-class="students-section" grid-class="group-stack">
                    <StudentGroup :title="t('team.types.lab')" :students="labStudents" />
                    <StudentGroup v-if="clubStudents.length > 0" :title="t('team.types.club')" :students="clubStudents" />
                </TeamSection>
            </transition>

            <!-- 优秀校友 -->
            <transition name="fade-slide" mode="out-in">
                <TeamSection v-if="activeCategory === 'alumni' || activeCategory === 'all'"
                    :title="t('team.alumni.title')" :description="t('team.alumni.description')"
                    section-class="alumni-section" grid-class="alumni-grid">
                    <TeamMemberCard v-for="member in alumniMembers" :key="member.id" :member="member"
                        card-type="alumni-card animate-on-scroll" />
                </TeamSection>
            </transition>
        </div>
    </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick, watch } from 'vue';
import { useI18n } from 'vue-i18n';
import { getPeopleList } from '@/services/publicContent.js';
import { initScrollAnimations } from '@/assets/js/animation.js';

// 导入组件
import TeamHeader from '@/components/team/TeamHeader.vue';
import TeamNavigation from '@/components/team/TeamNavigation.vue';
import TeamSection from '@/components/team/TeamSection.vue';
import TeamMemberCard from '@/components/team/TeamMemberCard.vue';
import StudentGroup from '@/components/team/StudentGroup.vue';

// 引入动画样式
import '@/components/team/animations.scss';

// 获取i18n实例
const { t } = useI18n();

// 团队分类
const teamCategories = [
    { value: 'all', labelKey: 'team.categories.all' },
    { value: 'mentors', labelKey: 'team.categories.mentors' },
    { value: 'students', labelKey: 'team.categories.students' },
    { value: 'alumni', labelKey: 'team.categories.alumni' }
];

// 当前选中的分类
const activeCategory = ref('all');

// 外部成员数据
const allTeamMembers = ref([]);

const isMentorMember = (member) => member && member.role === 'mentor'

const isAlumniMember = (member) => member && member.role === 'alumni'

const isStudentMember = (member) => {
    if (!member) return false
    return member.role === 'student'
}

const mentorMembers = computed(() => allTeamMembers.value.filter(isMentorMember))

const alumniMembers = computed(() => allTeamMembers.value.filter(isAlumniMember))

const labStudents = computed(() => {
    return allTeamMembers.value.filter((member) => isStudentMember(member) && (member.title === '实验室成员'))
})

const clubStudents = computed(() => {
    return allTeamMembers.value.filter((member) => isStudentMember(member) && (member.title === '社团成员'))
})

// 处理交互事件
const handleCategoryChange = (category) => {
    activeCategory.value = category;
};

onMounted(() => {
    getPeopleList({ allPages: true, pageSize: 200 }).catch(() => []).then((list) => {
        allTeamMembers.value = Array.isArray(list) ? list : []
        nextTick(() => {
            initScrollAnimations()
        })
    })
});

watch(activeCategory, () => {
    nextTick(() => {
        initScrollAnimations()
    })
})
</script>

<style lang="scss" scoped>
// 团队页面基础样式
.team-page {
    position: relative;
    background: linear-gradient(135deg, #f9fafb, #f0f2f5);
    overflow: hidden;
    min-height: 100vh;

    &::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 300px;
        background: linear-gradient(to bottom, rgba(0, 105, 255, 0.05), transparent);
        z-index: 0;
        pointer-events: none;
    }
}

// 团队内容区域
.team-content {
    position: relative;
    z-index: 1;
    padding: 0 20px;
    max-width: 1280px;
    margin: 0 auto;
}

// 容器样式
.container {
    width: 100%;
    max-width: 1280px;
    margin: 0 auto;
    padding: 0 20px;
}

// 添加全局的过渡效果
:deep(.el-button) {
    transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);

    &:hover {
        transform: translateY(-3px);
        box-shadow: 0 6px 15px rgba(0, 0, 0, 0.12);
    }
}

// 页面切换过渡效果
.fade-slide-enter-active,
.fade-slide-leave-active {
    transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
}

.fade-slide-enter-from {
    opacity: 0;
    transform: translateY(20px);
}

.fade-slide-leave-to {
    opacity: 0;
    transform: translateY(-20px);
}

// 响应式调整
@media (max-width: 480px) {
    .team-content {
        padding: 0 15px;
    }
}

// 动画入场效果增强
:deep(.animate-on-scroll) {
    opacity: 0;
    transform: translateY(30px);
    transition: opacity 0.8s ease-out, transform 0.8s ease-out;

    &.visible {
        opacity: 1;
        transform: translateY(0);
    }

    &:nth-child(even) {
        transition-delay: 0.2s;
    }

    &:nth-child(3n) {
        transition-delay: 0.3s;
    }
}
</style>
