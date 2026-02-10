<template>
  <div class="team-member-card" :class="cardType" role="button" tabindex="0" @click="showDetail = true"
    @keydown.enter="showDetail = true">
    <div class="member-avatar">
      <img :src="member.avatar" :alt="member.name" loading="lazy">
      <div class="member-avatar-overlay">
        <el-icon>
          <View />
        </el-icon>
      </div>
    </div>
    <div class="member-details">
      <div class="member-header">
        <h3 class="member-name">{{ member.name }}</h3>
        <div class="member-title">{{ displayTitle }}</div>
      </div>
      <div class="mentor-details" v-if="isMentor">
        <div class="mentor-bio" v-if="member.bio">{{ member.bio }}</div>
        <div class="mentor-research" v-if="displayResearch">
          <span class="label">{{ t('team.research') }}</span>
          <span>{{ displayResearch }}</span>
        </div>
        <div class="mentor-meta">
          <div class="meta-item" v-if="member.publications !== undefined">
            <el-icon>
              <Document />
            </el-icon>
            <span>{{ t('team.publications') }}: {{ member.publications }}</span>
          </div>
          <div class="meta-item" v-if="member.company">
            <el-icon>
              <OfficeBuilding />
            </el-icon>
            <span>{{ member.company }}</span>
          </div>
          <div class="meta-item" v-if="member.email">
            <el-icon>
              <Message />
            </el-icon>
            <span>{{ member.email }}</span>
          </div>
          <div class="meta-item" v-if="member.homepage">
            <el-icon>
              <Link />
            </el-icon>
            <a :href="member.homepage" target="_blank" rel="noopener noreferrer" @click.stop>{{ member.homepage }}</a>
          </div>
        </div>
      </div>
    </div>
  </div>
  <el-dialog v-model="showDetail" :title="member.name" width="560px" append-to-body>
    <div class="member-dialog">
      <div class="dialog-avatar">
        <img :src="member.avatar" :alt="member.name">
      </div>
      <div class="dialog-info">
        <div class="dialog-title">{{ displayTitle }}</div>
        <div class="dialog-bio" v-if="member.bio">{{ member.bio }}</div>
        <div class="dialog-research" v-if="displayResearch">
          <span class="label">{{ t('team.research') }}</span>
          <span>{{ displayResearch }}</span>
        </div>
        <div class="dialog-meta">
          <div class="meta-item" v-if="member.publications !== undefined">
            <el-icon>
              <Document />
            </el-icon>
            <span>{{ t('team.publications') }}: {{ member.publications }}</span>
          </div>
          <div class="meta-item" v-if="member.company">
            <el-icon>
              <OfficeBuilding />
            </el-icon>
            <span>{{ member.company }}</span>
          </div>
          <div class="meta-item" v-if="member.email">
            <el-icon>
              <Message />
            </el-icon>
            <span>{{ member.email }}</span>
          </div>
          <div class="meta-item" v-if="member.homepage">
            <el-icon>
              <Link />
            </el-icon>
            <a :href="member.homepage" target="_blank" rel="noopener noreferrer">{{ member.homepage }}</a>
          </div>
        </div>
      </div>
    </div>
    <template #footer>
      <el-button type="primary" @click="showDetail = false">OK</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { computed, ref } from 'vue';
import { useI18n } from 'vue-i18n';
import { Document, Message, OfficeBuilding, View, Link } from '@element-plus/icons-vue';

const { t } = useI18n();

// eslint-disable-next-line no-undef
const props = defineProps({
  member: {
    type: Object,
    required: true
  },
  cardType: {
    type: String,
    default: ''
  }
});

const showDetail = ref(false);

const displayTitle = computed(() => {
  const member = props.member || {};
  return member.title || '';
});

const displayResearch = computed(() => {
  const member = props.member || {};
  return member.research || '';
});

const isMentor = computed(() => {
  const member = props.member || {};
  return member.role === 'mentor';
});
</script>

<style lang="scss" scoped>
.team-member-card {
  background-color: white;
  border-radius: 14px;
  overflow: hidden;
  border: 1px solid #e5e7eb;
  box-shadow: 0 8px 20px rgba(15, 23, 42, 0.06);
  transition: box-shadow 0.25s ease, transform 0.25s ease, border-color 0.25s ease;
  display: flex;
  flex-direction: column;
  position: relative;
  cursor: pointer;

  &:focus-visible {
    outline: 2px solid #818cf8;
    outline-offset: 2px;
  }

  &:hover {
    box-shadow: 0 18px 36px rgba(15, 23, 42, 0.12);
    transform: translateY(-3px);
    border-color: #c7d2fe;

    .member-avatar img {
      transform: scale(1.03);
    }

    .member-avatar-overlay {
      opacity: 1;
    }
  }

  .member-avatar {
    width: 100%;
    height: auto;
    aspect-ratio: 1 / 1;
    overflow: hidden;
    position: relative;

    img {
      width: 100%;
      height: 100%;
      object-fit: contain;
      transition: transform 0.3s ease;
      background: #f8fafc;
    }

    .member-avatar-overlay {
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      background: rgba(26, 86, 219, 0.2);
      display: flex;
      justify-content: center;
      align-items: center;
      opacity: 0;
      transition: opacity 0.2s ease;

      .el-icon {
        font-size: 2rem;
        color: white;
        filter: drop-shadow(0 0 5px rgba(0, 0, 0, 0.3));
      }
    }
  }

  .member-details {
    padding: 14px 16px;
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .member-header {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .member-name {
    font-size: 1.15rem;
    font-weight: 600;
    margin-bottom: 2px;
    color: #1f2937;
  }

  .member-title {
    color: #1a56db;
    font-weight: 500;
    margin: 0;
    font-size: 0.95rem;
    display: -webkit-box;
    -webkit-line-clamp: 1;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }
}

.mentor-card {
  display: grid;
  grid-template-columns: 150px minmax(0, 1fr);
  align-items: stretch;
  gap: 16px;
  padding: 16px;

  .member-avatar {
    width: 150px;
    height: 150px;
    border-radius: 12px;
    align-self: start;
  }

  .member-details {
    padding: 0;
    gap: 10px;
    align-items: flex-start;
  }

  .member-header {
    flex-direction: row;
    align-items: baseline;
    gap: 10px;
  }

  .member-title {
    font-size: 0.98rem;
    margin: 0;
  }

  .mentor-details {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .mentor-bio {
    color: #374151;
    font-size: 0.92rem;
    line-height: 1.6;
    word-break: break-word;
  }

  .mentor-research {
    color: #4b5563;
    font-size: 0.9rem;
    line-height: 1.6;
    display: flex;
    flex-wrap: wrap;
    gap: 6px;

    .label {
      color: #6b7280;
    }
  }

  .mentor-meta {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px 16px;

    .meta-item {
      display: flex;
      align-items: center;
      gap: 6px;
      color: #6b7280;
      font-size: 0.9rem;

      a {
        color: #1a56db;
        text-decoration: none;
      }

      a:hover {
        text-decoration: underline;
      }
    }
  }
}

.student-card {
  .member-details {
    padding: 14px 16px;
  }

  .member-name {
    font-size: 1.05rem;
  }

  .member-title {
    font-size: 0.9rem;
    color: #7c3aed;
  }
}

.alumni-card {
  background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);

  .member-details {
    padding: 14px 16px;
  }

  .member-name {
    font-size: 1.05rem;
  }

  .member-title {
    font-size: 0.9rem;
    color: #0ea5e9;
  }
}

.member-dialog {
  display: flex;
  gap: 16px;
  align-items: flex-start;
}

.dialog-avatar {
  width: 140px;
  height: 140px;
  border-radius: 12px;
  overflow: hidden;
  background: #f8fafc;
  border: 1px solid #e5e7eb;

  img {
    width: 100%;
    height: 100%;
    object-fit: contain;
  }
}

.dialog-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.dialog-title {
  font-size: 1rem;
  color: #1a56db;
  font-weight: 600;
}

.dialog-bio {
  color: #374151;
  font-size: 0.92rem;
  line-height: 1.6;
}

.dialog-research {
  color: #4b5563;
  font-size: 0.9rem;
  line-height: 1.6;

  .label {
    color: #6b7280;
    margin-right: 6px;
  }
}

.dialog-meta {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #6b7280;
  font-size: 0.9rem;

  a {
    color: #1a56db;
    text-decoration: none;
  }

  a:hover {
    text-decoration: underline;
  }
}

@media (max-width: 768px) {
  .mentor-card {
    grid-template-columns: 120px minmax(0, 1fr);
    padding: 14px;

    .member-avatar {
      width: 120px;
      height: 120px;
    }
  }

  .member-dialog {
    flex-direction: column;
    align-items: center;
    text-align: center;
  }

  .dialog-info {
    align-items: center;
  }
}

@media (max-width: 600px) {
  .mentor-card {
    grid-template-columns: 1fr;
    justify-items: center;
    text-align: center;

    .member-avatar {
      width: 140px;
      height: 140px;
    }

    .member-details {
      align-items: center;
    }

    .mentor-meta {
      grid-template-columns: 1fr;
      justify-items: center;
    }
  }
}
</style>
