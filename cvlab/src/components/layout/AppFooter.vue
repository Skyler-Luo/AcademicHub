<template>
  <footer class="app-footer">
    <div class="container">
      <div class="footer-content">
        <div class="footer-section about">
          <h3>Sisyphus CV Lab</h3>
          <p>{{ t('footer.about') }}</p>
          <div class="social-links">
            <router-link :to="labHomeRoute" :aria-label="t('footer.actions.home')">
              <el-icon>
                <HomeFilled />
              </el-icon>
            </router-link>
            <a :href="mapUrl" target="_blank" rel="noopener noreferrer" :aria-label="t('footer.actions.map')">
              <el-icon>
                <Position />
              </el-icon>
            </a>
            <a href="" @click.prevent="handleShare" :aria-label="t('footer.actions.share')">
              <el-icon>
                <Share />
              </el-icon>
            </a>
          </div>
        </div>

        <div class="footer-section links">
          <h3>{{ t('footer.quickLinks') }}</h3>
          <ul>
            <li v-for="link in quickLinks" :key="link.to">
              <router-link :to="link.to">{{ link.label }}</router-link>
            </li>
          </ul>
        </div>

        <div class="footer-section contact">
          <h3>{{ t('footer.contact') }}</h3>
          <ul class="contact-info">
            <li>
              <el-icon>
                <Location />
              </el-icon>
              <span>{{ t('footer.address') }}</span>
            </li>
            <li>
              <el-icon>
                <Message />
              </el-icon>
              <span>sisyphus@example.edu.cn</span>
            </li>
            <li>
              <el-icon>
                <Phone />
              </el-icon>
              <span>+86 123 4567 8901</span>
            </li>
          </ul>
        </div>
      </div>

      <div class="footer-bottom">
        <p>{{ t('footer.copyright', { year: new Date().getFullYear() }) }}</p>
      </div>
    </div>
  </footer>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { HomeFilled, Position, Share, Location, Message, Phone } from '@element-plus/icons-vue'

const route = useRoute()
const { t, locale } = useI18n()

const quickLinks = computed(() => {
  const isInternalCommunity = route.path.startsWith('/community')
  if (isInternalCommunity) {
    return [
      { to: '/community', label: t('nav.communityHome') },
      { to: '/community/articles', label: t('nav.articles') },
      { to: '/community/resources', label: t('nav.resources') },
      { to: '/community/calendar', label: t('nav.calendar') },
      { to: '/community/notifications', label: t('notifications.title') },
      { to: '/community/profile', label: t('nav.profile') }
    ]
  }
  return [
    { to: '/', label: t('nav.home') },
    { to: '/team', label: t('nav.team') },
    { to: '/research', label: t('nav.research') },
    { to: '/news', label: t('nav.news') },
    { to: '/about', label: t('nav.about') },
    { to: '/community', label: t('nav.community') }
  ]
})

const labHomeRoute = computed(() => (route.path.startsWith('/community') ? '/community' : '/'))
const mapKeyword = computed(() => (locale.value.startsWith('en')
  ? 'Jinling Institute of Technology, Jiangning Campus'
  : '金陵科技学院江宁校区'))
const mapUrl = computed(() => `https://uri.amap.com/search?keyword=${encodeURIComponent(mapKeyword.value)}`)

const handleShare = async () => {
  const shareData = {
    title: t('footer.shareTitle'),
    text: t('footer.shareText'),
    url: window.location.href
  }
  if (navigator.share) {
    try {
      await navigator.share(shareData)
    } catch { }
    return
  }
  let copied = false
  try {
    await navigator.clipboard.writeText(shareData.url)
    copied = true
  } catch {
    // 剪贴板权限被拒绝时提示复制失败。
  }
  const { ElMessage } = await import('element-plus/es/components/message/index')
  if (copied) ElMessage.success(t('footer.copySuccess'))
  else ElMessage.error(t('footer.copyFail'))
}
</script>

<style lang="scss" scoped>
.app-footer {
  background: linear-gradient(to bottom, #2c3e50, #1e293b);
  color: #fff;
  padding: 60px 0 30px;
  position: relative;
  overflow: hidden;

  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background-image: url('data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI2MCIgaGVpZ2h0PSI2MCIgdmlld0JveD0iMCAwIDYwIDYwIj48ZyBmaWxsPSJub25lIj48cGF0aCBkPSJNMzAgNDVMMTUgMzBMMzAgMTVMNDUgMzBMMzAgNDVaIiBzdHJva2U9IiMzNDQ5NjciIHN0cm9rZS13aWR0aD0iMC41IiBvcGFjaXR5PSIwLjEiLz48Y2lyY2xlIGN4PSI0MCIgY3k9IjIwIiByPSIzIiBmaWxsPSIjMzQ0OTY3IiBvcGFjaXR5PSIwLjEiLz48L2c+PC9zdmc+');
    opacity: 0.05;
    z-index: 0;
  }

  &::after {
    content: '';
    position: absolute;
    top: -50px;
    right: -50px;
    width: 200px;
    height: 200px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(255, 153, 0, 0.15) 0%, rgba(255, 153, 0, 0) 70%);
    z-index: 0;
    opacity: 0.3;
  }
}

.container {
  width: 100%;
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  position: relative;
  z-index: 1;
}

.footer-content {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 30px;
}

.footer-section {
  h3 {
    color: #fff;
    font-size: 20px;
    margin-bottom: 20px;
    position: relative;
    text-align: center;

    &:after {
      content: '';
      position: absolute;
      left: 50%;
      transform: translateX(-50%);
      bottom: -8px;
      width: 40px;
      height: 2px;
      background: linear-gradient(90deg, var(--accent-color), rgba(255, 153, 0, 0.7));
      border-radius: 2px;
      transition: width 0.3s ease;
    }
  }

  &:hover h3:after {
    width: 60px;
  }
}

.footer-section.contact {
  text-align: center;

  .contact-info {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    width: fit-content;
    margin: 0 auto;
    padding: 0;
  }
}

.about {
  p {
    line-height: 1.6;
    margin-bottom: 20px;
  }

  .social-links {
    display: flex;
    gap: 15px;
    justify-content: center;
    width: fit-content;
    margin: 0 auto;

    a {
      display: flex;
      align-items: center;
      justify-content: center;
      width: 36px;
      height: 36px;
      background-color: rgba(255, 255, 255, 0.1);
      border-radius: 50%;
      color: #fff;
      font-size: 18px;
      transition: all 0.3s;

      &:hover {
        background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
        transform: translateY(-3px);
        box-shadow: 0 5px 15px rgba(0, 0, 0, 0.2);
      }
    }
  }
}

.links {
  text-align: center;

  ul {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    align-items: center;

    li {
      margin-bottom: 12px;
      transition: transform 0.3s ease;

      &:hover {
        transform: translateX(5px);
      }

      a {
        color: rgba(255, 255, 255, 0.8);
        transition: color 0.3s;
        position: relative;
        padding-left: 0;

        &::before {
          content: '';
          position: absolute;
          left: -15px;
          top: 50%;
          transform: translateY(-50%);
          width: 0;
          height: 0;
          border-style: solid;
          border-width: 4px 0 4px 6px;
          border-color: transparent transparent transparent var(--accent-color);
          opacity: 0;
          transition: all 0.3s ease;
        }

        &:hover {
          color: var(--accent-color);
          padding-left: 15px;

          &::before {
            opacity: 1;
            left: 0;
          }
        }
      }
    }
  }
}

.contact-info {
  list-style: none;

  li {
    display: flex;
    align-items: center;
    justify-content: flex-start;
    margin-bottom: 15px;
    transition: transform 0.3s ease;

    &:hover {
      transform: translateX(5px);
    }

    .el-icon {
      margin-right: 10px;
      color: var(--accent-color);
      background-color: rgba(255, 255, 255, 0.1);
      padding: 8px;
      border-radius: 50%;
      transition: all 0.3s ease;
    }

    &:hover .el-icon {
      background-color: rgba(255, 153, 0, 0.2);
      transform: scale(1.1);
    }
  }
}

.footer-bottom {
  text-align: center;
  padding-top: 30px;
  margin-top: 40px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  position: relative;

  &::before {
    content: '';
    position: absolute;
    left: 50%;
    top: -1px;
    transform: translateX(-50%);
    width: 100px;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255, 153, 0, 0.5), transparent);
  }

  p {
    color: rgba(255, 255, 255, 0.6);
    font-size: 14px;
    transition: color 0.3s ease;

    &:hover {
      color: rgba(255, 255, 255, 0.8);
    }
  }
}

@media (max-width: 992px) {
  .footer-content {
    grid-template-columns: 1fr 1fr;
  }

  .about {
    grid-column: span 2;
  }
}

@media (max-width: 768px) {
  .footer-content {
    grid-template-columns: 1fr;
    gap: 24px;
  }

  .about {
    grid-column: span 1;
  }

  .footer-section {
    margin-bottom: 0;

    h3 {
      font-size: 18px;
      margin-bottom: 12px;
    }
  }

  .about {
    text-align: center;

    p {
      margin-bottom: 16px;
      font-size: 14px;
    }

    .social-links {
      justify-content: center;
      gap: 12px;

      a {
        width: 34px;
        height: 34px;
      }
    }
  }

  .links {
    ul {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 10px 14px;

      li {
        margin-bottom: 0;

        a {
          display: block;
          padding: 8px 10px;
          border-radius: 8px;
          background: rgba(255, 255, 255, 0.06);
          text-align: center;
        }
      }
    }
  }

  .contact-info {
    display: grid;
    gap: 12px;

    li {
      margin-bottom: 0;
      padding: 10px 12px;
      border-radius: 10px;
      background: rgba(255, 255, 255, 0.06);

      .el-icon {
        margin-right: 8px;
        padding: 6px;
      }
    }
  }

  .footer-bottom {
    margin-top: 24px;
    padding-top: 20px;
  }
}

@media (max-width: 480px) {
  .app-footer {
    padding: 24px 0 20px;

    &::before,
    &::after {
      display: none;
    }
  }

  .container {
    padding: 0 14px;
  }

  .footer-content {
    display: none;
  }

  .footer-bottom {
    margin-top: 0;
    padding-top: 0;
    border-top: none;

    &::before {
      display: none;
    }

    p {
      font-size: 12px;
      line-height: 1.4;
    }
  }
}
</style>
