<template>
    <div class="research-page">
        <h1 class="page-title">研究成果</h1>

        <el-tabs v-model="activeTab" class="research-tabs" @tab-click="handleTabClick">
            <el-tab-pane label="学术论文" name="papers">
                <div class="search-filter">
                    <el-input v-model="searchText" placeholder="搜索论文关键词" :prefix-icon="Search" clearable
                        @input="filterPapers" />
                    <el-select v-model="yearFilter" placeholder="年份筛选" clearable @change="filterPapers">
                        <el-option v-for="year in availableYears" :key="year" :label="year" :value="year" />
                    </el-select>
                </div>

                <div class="papers-list">
                    <el-empty v-if="filteredPapers.length === 0" description="暂无相关论文" />
                    <el-card v-for="paper in paginatedPapers" :key="paper.id" class="paper-item">
                        <div class="paper-title">{{ paper.title }}</div>
                        <div class="paper-authors">{{ paper.authors }}</div>
                        <div class="paper-journal">
                            <span class="journal-name">{{ paper.journal }}</span>
                            <span class="paper-year">{{ paper.year }}</span>
                        </div>
                        <div v-if="paper.abstract" class="paper-abstract"
                            :class="{ 'is-collapsed': !isAbstractExpanded(paper.id) }"
                            :ref="(el) => setAbstractRef(el, paper.id)">
                            {{ paper.abstract }}
                        </div>
                        <div v-if="paper.abstract && isAbstractOverflow(paper.id)" class="paper-abstract-actions">
                            <el-button type="primary" link size="small" @click.stop="toggleAbstract(paper.id)">
                                {{ isAbstractExpanded(paper.id) ? '收起' : '展开' }}
                            </el-button>
                        </div>
                        <div class="paper-links">
                            <el-button v-if="paper.pdfLink" type="primary" size="small"
                                @click="openLink(paper.pdfLink)">
                                PDF
                            </el-button>
                            <el-button v-if="paper.doiLink" type="info" size="small" @click="openLink(paper.doiLink)">
                                DOI
                            </el-button>
                            <el-button v-if="paper.codeLink" type="success" size="small"
                                @click="openLink(paper.codeLink)">
                                代码
                            </el-button>
                        </div>
                    </el-card>
                </div>

                <el-pagination :pager-count="5" v-if="filteredPapers.length > pageSize" v-model:current-page="currentPage"
                    v-model:page-size="pageSize" :page-sizes="[5, 10, 20]" :total="filteredPapers.length"
                    layout="total, sizes, prev, pager, next" class="pagination" />
            </el-tab-pane>

            <el-tab-pane label="研究项目" name="projects">
                <div class="search-filter">
                    <el-input v-model="projectSearchText" placeholder="搜索项目关键词" :prefix-icon="Search" clearable
                        @input="filterProjects" />
                    <el-select v-model="projectStatusFilter" placeholder="状态筛选" clearable @change="filterProjects">
                        <el-option v-for="status in availableProjectStatuses" :key="status"
                            :label="getProjectStatusLabel(status)" :value="status" />
                    </el-select>
                </div>

                <div class="projects-grid" :class="{ 'is-empty': filteredProjects.length === 0 }">
                    <el-empty v-if="filteredProjects.length === 0" description="暂无相关项目" />
                    <el-card v-for="project in paginatedProjects" :key="project.id" class="project-card">
                        <div class="project-header">
                            <h3>{{ project.title }}</h3>
                            <el-tag>{{ getProjectStatusLabel(project.status) }}</el-tag>
                        </div>
                        <div class="project-duration">{{ project.startDate }} - {{ project.endDate || "进行中" }}</div>
                        <div class="project-description">{{ project.description }}</div>
                        <div class="project-members">
                            <span class="label">参与人员:</span> {{ project.members }}
                        </div>
                        <div class="project-links">
                            <el-button v-if="project.websiteLink" type="primary" size="small"
                                @click="openLink(project.websiteLink)">
                                项目主页
                            </el-button>
                            <el-button v-if="project.codeLink" type="success" size="small"
                                @click="openLink(project.codeLink)">
                                代码仓库
                            </el-button>
                        </div>
                    </el-card>
                </div>
                <el-pagination :pager-count="5" v-if="filteredProjects.length > pageSize" v-model:current-page="currentPage"
                    v-model:page-size="pageSize" :page-sizes="[5, 10, 20]" :total="filteredProjects.length"
                    layout="total, sizes, prev, pager, next" class="pagination" />
            </el-tab-pane>

            <el-tab-pane label="专利技术" name="patents">
                <div class="patents-list">
                    <div class="search-filter">
                        <el-input v-model="patentSearchText" placeholder="搜索专利关键词" :prefix-icon="Search" clearable
                            @input="filterPatents" />
                        <el-select v-model="patentStatusFilter" placeholder="状态筛选" clearable
                            @change="filterPatents">
                            <el-option v-for="status in availablePatentStatuses" :key="status" :label="status"
                                :value="status" />
                        </el-select>
                    </div>
                    <el-empty v-if="filteredPatents.length === 0" description="暂无相关专利" />
                    <el-table v-else :data="paginatedPatents" style="width: 100%">
                        <el-table-column prop="title" label="专利名称" min-width="200" />
                        <el-table-column prop="inventors" label="发明人" min-width="150" />
                        <el-table-column prop="patentNumber" label="专利号" min-width="120" />
                        <el-table-column prop="applicationDate" label="申请日期" min-width="100" />
                        <el-table-column prop="grantDate" label="授权日期" min-width="100" />
                        <el-table-column prop="status" label="状态" min-width="80">
                            <template #default="scope">
                                <el-tag :type="getPatentStatusType(scope.row.status)">
                                    {{ scope.row.status }}
                                </el-tag>
                            </template>
                        </el-table-column>
                    </el-table>
                </div>
                <el-pagination :pager-count="5" v-if="filteredPatents.length > pageSize" v-model:current-page="currentPage"
                    v-model:page-size="pageSize" :page-sizes="[5, 10, 20]" :total="filteredPatents.length"
                    layout="total, sizes, prev, pager, next" class="pagination" />
            </el-tab-pane>
        </el-tabs>
    </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, nextTick, watch } from 'vue';
import { Search } from '@element-plus/icons-vue';
import { getPublications, getProjects, getPatents } from '@/services/publicContent.js';

// 当前选中的标签页
const activeTab = ref('papers');
const searchText = ref('');
const yearFilter = ref('');
const projectSearchText = ref('');
const projectStatusFilter = ref('');
const patentSearchText = ref('');
const patentStatusFilter = ref('');

// 分页数据
const currentPage = ref(1);
const pageSize = ref(10);

// 外部研究成果数据
const papers = ref([]);

const projects = ref([]);

const patents = ref([]);

const abstractExpandedIds = ref(new Set());
const abstractOverflowIds = ref(new Set());
const abstractRefs = ref(new Map());

const isAbstractExpanded = (paperId) => abstractExpandedIds.value.has(paperId);
const isAbstractOverflow = (paperId) => abstractOverflowIds.value.has(paperId);

const toggleAbstract = (paperId) => {
    const next = new Set(abstractExpandedIds.value);
    if (next.has(paperId)) next.delete(paperId);
    else next.add(paperId);
    abstractExpandedIds.value = next;
};

const setAbstractRef = (el, paperId) => {
    const map = abstractRefs.value;
    if (el) map.set(paperId, el);
    else map.delete(paperId);
};

const updateAbstractOverflow = () => {
    const next = new Set();
    abstractRefs.value.forEach((el, paperId) => {
        if (!el) return;
        const wasCollapsed = el.classList.contains('is-collapsed');
        if (!wasCollapsed) el.classList.add('is-collapsed');
        const isOverflow = el.scrollHeight > el.clientHeight + 1;
        if (!wasCollapsed) el.classList.remove('is-collapsed');
        if (isOverflow) next.add(paperId);
    });
    abstractOverflowIds.value = next;
};

// 计算可用的年份选项
const availableYears = computed(() => {
    const years = new Set();
    papers.value.forEach(paper => {
        if (paper.year !== undefined && paper.year !== null && paper.year !== '') {
            years.add(String(paper.year));
        }
    });
    return Array.from(years).sort((a, b) => Number(b) - Number(a));
});

const availableProjectStatuses = computed(() => {
    const statuses = new Set();
    projects.value.forEach(project => {
        if (project.status !== undefined && project.status !== null && project.status !== '') {
            statuses.add(String(project.status));
        }
    });
    return Array.from(statuses);
});

const availablePatentStatuses = computed(() => {
    const statuses = new Set();
    patents.value.forEach(patent => {
        if (patent.status !== undefined && patent.status !== null && patent.status !== '') {
            statuses.add(String(patent.status));
        }
    });
    return Array.from(statuses);
});

// 过滤后的论文列表
const filteredPapers = computed(() => {
    let result = [...papers.value];

    if (searchText.value) {
        const keyword = searchText.value.toLowerCase();
        result = result.filter(paper =>
            (paper.title || '').toLowerCase().includes(keyword) ||
            (paper.abstract || '').toLowerCase().includes(keyword) ||
            (paper.authors || '').toLowerCase().includes(keyword)
        );
    }

    if (yearFilter.value) {
        result = result.filter(paper => String(paper.year) === String(yearFilter.value));
    }

    return result;
});

const filteredProjects = computed(() => {
    let result = [...projects.value];

    if (projectSearchText.value) {
        const keyword = projectSearchText.value.toLowerCase();
        result = result.filter(project =>
            (project.title || '').toLowerCase().includes(keyword) ||
            (project.description || '').toLowerCase().includes(keyword) ||
            (project.members || '').toLowerCase().includes(keyword)
        );
    }

    if (projectStatusFilter.value) {
        result = result.filter(project => String(project.status) === String(projectStatusFilter.value));
    }

    return result;
});

const filteredPatents = computed(() => {
    let result = [...patents.value];

    if (patentSearchText.value) {
        const keyword = patentSearchText.value.toLowerCase();
        result = result.filter(patent =>
            (patent.title || '').toLowerCase().includes(keyword) ||
            (patent.inventors || '').toLowerCase().includes(keyword) ||
            (patent.patentNumber || '').toLowerCase().includes(keyword)
        );
    }

    if (patentStatusFilter.value) {
        result = result.filter(patent => String(patent.status) === String(patentStatusFilter.value));
    }

    return result;
});

const paginatedPapers = computed(() => {
    const start = (currentPage.value - 1) * pageSize.value;
    const end = start + pageSize.value;
    return filteredPapers.value.slice(start, end);
});

const paginatedProjects = computed(() => {
    const start = (currentPage.value - 1) * pageSize.value;
    const end = start + pageSize.value;
    return filteredProjects.value.slice(start, end);
});

const paginatedPatents = computed(() => {
    const start = (currentPage.value - 1) * pageSize.value;
    const end = start + pageSize.value;
    return filteredPatents.value.slice(start, end);
});

watch(paginatedPapers, async () => {
    await nextTick();
    updateAbstractOverflow();
});

// 处理标签页切换
const handleTabClick = () => {
    // 重置分页
    currentPage.value = 1;

    // 应用ResizeObserver修复
    nextTick(() => {
        resizeObserverFix();
    });
};

// 处理论文过滤
const filterPapers = () => {
    // 重置分页
    currentPage.value = 1;

    // 应用ResizeObserver修复
    nextTick(() => {
        resizeObserverFix();
    });
};

const getProjectStatusLabel = (status) => {
    const map = {
        ongoing: '进行中',
        completed: '已完成',
        paused: '已暂停',
        planning: '规划中'
    };
    return map[status] || status || '';
};

const filterProjects = () => {
    currentPage.value = 1;
};

const filterPatents = () => {
    currentPage.value = 1;
};

// 打开外部链接
const openLink = (url) => {
    window.open(url, '_blank');
};

// 获取专利状态对应的标签类型
const getPatentStatusType = (status) => {
    switch (status) {
        case '已授权':
            return 'success';
        case '审查中':
            return 'warning';
        case '已驳回':
            return 'danger';
        default:
            return 'info';
    }
};

// 防止ResizeObserver错误的辅助函数
const useResizeObserverFix = () => {
    const resizeObserverFix = () => {
        // 使用nextTick确保DOM更新后再执行操作
        nextTick(() => {
            window.requestAnimationFrame(() => {
                window.requestAnimationFrame(() => {
                    // 这个嵌套的requestAnimationFrame可以帮助解决ResizeObserver循环问题
                });
            });
        });
    };

    return { resizeObserverFix };
};

const { resizeObserverFix } = useResizeObserverFix();

const handleResize = () => {
    resizeObserverFix();
    updateAbstractOverflow();
};

onMounted(() => {
    // 拉取数据
    getPublications({ allPages: true, pageSize: 100 }).then(list => {
        if (Array.isArray(list)) papers.value = list;
    }).catch(() => { papers.value = []; });

    getProjects({ allPages: true, pageSize: 50 }).then(list => {
        if (Array.isArray(list)) projects.value = list;
    }).catch(() => { projects.value = []; });

    getPatents({ allPages: true, pageSize: 50 }).then(list => {
        if (Array.isArray(list)) patents.value = list;
    }).catch(() => { patents.value = []; });

    // 添加ResizeObserver修复
    handleResize();

    // 监听窗口调整大小事件，应用修复
    window.addEventListener('resize', handleResize);

    // 监听标签页变化，应用修复
    const tabsElement = document.querySelector('.research-tabs');
    if (tabsElement) {
        tabsElement.addEventListener('click', handleResize);
    }
});

onBeforeUnmount(() => {
    // 清理事件监听器
    window.removeEventListener('resize', handleResize);

    const tabsElement = document.querySelector('.research-tabs');
    if (tabsElement) {
        tabsElement.removeEventListener('click', handleResize);
    }
});
</script>

<style lang="scss" scoped>
.research-page {
    padding: 20px;
    max-width: 1200px;
    margin: 0 auto;

    .page-title {
        text-align: center;
        margin-bottom: 30px;
        font-size: 28px;
        font-weight: bold;
    }

    .research-tabs {
        margin-bottom: 20px;
    }

    .search-filter {
        display: flex;
        gap: 15px;
        margin-bottom: 20px;
        flex-wrap: wrap;

        .el-input {
            max-width: 300px;
        }

        @media (max-width: 768px) {
            flex-direction: column;

            .el-input,
            .el-select {
                max-width: 100%;
            }
        }
    }

    .papers-list {
        display: flex;
        flex-direction: column;
        gap: 20px;
        margin-bottom: 20px;

        .paper-item {
            .paper-title {
                font-size: 18px;
                font-weight: bold;
                margin-bottom: 10px;
            }

            .paper-authors {
                color: #666;
                margin-bottom: 5px;
            }

            .paper-journal {
                margin-bottom: 10px;

                .journal-name {
                    font-style: italic;
                }

                .paper-year {
                    margin-left: 10px;
                    color: #666;
                }
            }

            .paper-abstract {
                color: #333;
                margin-bottom: 8px;
                line-height: 1.6;
                word-break: break-word;

                &.is-collapsed {
                    display: -webkit-box;
                    -webkit-line-clamp: 3;
                    line-clamp: 3;
                    -webkit-box-orient: vertical;
                    overflow: hidden;
                }
            }

            .paper-abstract-actions {
                margin-bottom: 15px;
                display: flex;
                justify-content: flex-end;
            }

            .paper-links {
                display: flex;
                gap: 10px;
            }
        }
    }

    .projects-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
        gap: 20px;

        &.is-empty {
            min-height: 320px;
            place-content: center;
            justify-items: center;

            >.el-empty {
                grid-column: 1 / -1;
            }
        }

        .project-card {
            height: 100%;

            .project-header {
                display: flex;
                justify-content: space-between;
                align-items: flex-start;
                margin-bottom: 10px;

                h3 {
                    margin: 0;
                }
            }

            .project-duration {
                color: #666;
                font-size: 14px;
                margin-bottom: 15px;
            }

            .project-description {
                margin-bottom: 15px;
                line-height: 1.6;
            }

            .project-members {
                margin-bottom: 15px;

                .label {
                    font-weight: bold;
                }
            }

            .project-links {
                display: flex;
                gap: 10px;
            }
        }
    }

    .patents-list {
        .el-table {
            margin-bottom: 20px;
        }
    }

    .pagination {
        display: flex;
        justify-content: center;
        margin-top: 20px;
    }

    @media (max-width: 768px) {
        .projects-grid {
            grid-template-columns: 1fr;
        }
    }
}
</style>
