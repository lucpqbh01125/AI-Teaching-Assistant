<template>
  <div class="auth-bg">
    <VLanguageSwitcher :floating="true" />

    <div v-if="!isMobile" class="container" :class="{ active: !isSignin }">
      <div class="form-box login">
        <LoginForm :prefilled-email="prefilledEmail" />
      </div>
      <div class="form-box register">
        <SignupForm @signup-success="handleSignupSuccess" />
      </div>
      <div class="toggle-box">
        <div class="toggle-panel toggle-left">
          <div class="brand-badge">
            <img :src="logoImg" :alt="t('app.name')" class="brand-logo" />
            <span>{{ t('app.shortName') }}</span>
          </div>

          <svg viewBox="0 0 180 100" fill="none" class="auth-art" aria-hidden="true">
            <rect x="20" y="16" width="96" height="66" rx="12" fill="currentColor" opacity="0.16" />
            <rect x="34" y="30" width="52" height="7" rx="3.5" fill="currentColor" opacity="0.7" />
            <rect x="34" y="44" width="68" height="6" rx="3" fill="currentColor" opacity="0.35" />
            <rect x="34" y="56" width="46" height="6" rx="3" fill="currentColor" opacity="0.35" />
            <circle cx="138" cy="36" r="20" fill="currentColor" opacity="0.2" />
            <path
              d="M138 26 L141 33 L148 36 L141 39 L138 46 L135 39 L128 36 L135 33 Z"
              fill="currentColor"
            />
            <rect x="108" y="62" width="52" height="24" rx="8" fill="currentColor" opacity="0.22" />
          </svg>

          <h1>{{ t('auth.welcomeBackTitle') }}</h1>
          <p>{{ t('auth.noAccountPrompt') }}</p>

          <div class="feature-pills">
            <span class="feature-pill">
              <VIcon :icon="APP_ICONS.SPARKLES" size="0.9286rem" />
              <span>{{ t('auth.featureAi') }}</span>
            </span>
            <span class="feature-pill">
              <VIcon :icon="APP_ICONS.DOCUMENTS" size="0.9286rem" />
              <span>{{ t('auth.featureDocs') }}</span>
            </span>
            <span class="feature-pill">
              <VIcon :icon="APP_ICONS.CALENDAR" size="0.9286rem" />
              <span>{{ t('auth.featureSchedule') }}</span>
            </span>
          </div>

          <button class="btn" type="button" @click="isSignin = false">
            {{ t('auth.registerButton') }}
          </button>
        </div>

        <div class="toggle-panel toggle-right">
          <div class="brand-badge">
            <img :src="logoImg" :alt="t('app.name')" class="brand-logo" />
            <span>{{ t('app.shortName') }}</span>
          </div>

          <svg viewBox="0 0 180 100" fill="none" class="auth-art" aria-hidden="true">
            <circle cx="90" cy="50" r="36" fill="currentColor" opacity="0.16" />
            <rect x="52" y="28" width="76" height="44" rx="10" fill="currentColor" opacity="0.24" />
            <circle cx="72" cy="50" r="8" fill="currentColor" opacity="0.85" />
            <rect x="88" y="42" width="28" height="6" rx="3" fill="currentColor" opacity="0.7" />
            <rect x="88" y="53" width="20" height="5" rx="2.5" fill="currentColor" opacity="0.45" />
          </svg>

          <h1>{{ t('auth.niceToSeeYouTitle') }}</h1>
          <p>{{ t('auth.hasAccountPrompt') }}</p>

          <button class="btn" type="button" @click="isSignin = true">
            {{ t('auth.loginButton') }}
          </button>
        </div>
      </div>
    </div>

    <div v-else class="mobile-auth-shell">
      <div class="mobile-auth-card">
        <div class="mobile-auth-hero">
          <div class="mobile-auth-brand">
            <img :src="logoImg" :alt="t('app.name')" class="mobile-auth-logo" />
            <div class="mobile-auth-brand-text">
              <h1>{{ t('app.shortName') }}</h1>
              <p>{{ isSignin ? t('auth.welcomeBackTitle') : t('auth.niceToSeeYouTitle') }}</p>
            </div>
          </div>

          <div class="mobile-auth-tabs" role="tablist">
            <button
              type="button"
              role="tab"
              class="mobile-auth-tab"
              :class="{ 'is-active': isSignin }"
              :aria-selected="isSignin"
              @click="isSignin = true"
            >
              {{ t('auth.loginButton') }}
            </button>
            <button
              type="button"
              role="tab"
              class="mobile-auth-tab"
              :class="{ 'is-active': !isSignin }"
              :aria-selected="!isSignin"
              @click="isSignin = false"
            >
              {{ t('auth.signupButton') }}
            </button>
          </div>
        </div>

        <div class="mobile-auth-body">
          <LoginForm v-if="isSignin" :prefilled-email="prefilledEmail" />
          <SignupForm v-else @signup-success="handleSignupSuccess" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onBeforeUnmount } from 'vue'
import { useI18n } from 'vue-i18n'
import logoImg from '@/assets/images/logo.png'
import { useResponsive } from '@/composables'
import { APP_ICONS, UI_TIMING } from '@/constants'
import VLanguageSwitcher from '@/views/components/VLanguageSwitcher/VLanguageSwitcher.vue'
import VIcon from '@/views/components/VIcon/VIcon.vue'
import LoginForm from '@/views/sections/Auth/LoginForm.vue'
import SignupForm from '@/views/sections/Auth/SignupForm.vue'

const { t } = useI18n()
const { isMobile } = useResponsive()

const isSignin = ref(true)
const prefilledEmail = ref('')
let switchTimer = null

const handleSignupSuccess = ({ email }) => {
  prefilledEmail.value = email || ''
  if (switchTimer !== null) clearTimeout(switchTimer)
  switchTimer = setTimeout(() => {
    switchTimer = null
    isSignin.value = true
  }, UI_TIMING.AUTH_PANEL_SWITCH_MS)
}

onBeforeUnmount(() => {
  if (switchTimer !== null) {
    clearTimeout(switchTimer)
    switchTimer = null
  }
})
</script>

<style scoped>
.auth-bg {
  background:
    radial-gradient(circle at 12% 18%, var(--color-primary-100) 0%, transparent 46%),
    radial-gradient(circle at 88% 82%, var(--color-accent-50) 0%, transparent 48%),
    var(--color-bg);
  min-height: 100dvh;
  width: 100%;
  display: flex;
  justify-content: center;
  align-items: center;
  padding: calc(1.4286rem + var(--safe-top, 0rem)) 1.4286rem calc(1.4286rem + var(--safe-bottom, 0rem));
  font-family: var(--font-sans);
  box-sizing: border-box;
}

.container {
  position: relative;
  width: min(64.2857rem, 100%);
  height: 42.1429rem;
  background: var(--color-white);
  border: 0.0714rem solid var(--color-slate-200);
  border-radius: 2.1429rem;
  box-shadow: 0 1.4286rem 3.5714rem var(--color-ink-alpha-12);
  overflow: hidden;
}

.container h1 {
  font-size: 2.1429rem;
  margin: 0;
  line-height: 1.2;
}

.container p {
  font-size: 0.9643rem;
  margin: 0.7143rem 0;
  opacity: 0.92;
}

.brand-badge {
  display: inline-flex;
  align-items: center;
  gap: 0.5714rem;
  padding: 0.3571rem 0.8571rem;
  border-radius: var(--radius-pill, 71.3571rem);
  background: var(--color-surface-alpha-16);
  border: 0.0714rem solid var(--color-surface-alpha-24);
  font-weight: 600;
  font-size: 0.9286rem;
  margin-bottom: 0.7143rem;
}

.brand-logo {
  width: 1.5714rem;
  height: 1.5714rem;
  object-fit: contain;
  border-radius: 50%;
  background: var(--color-white);
  padding: 0.1429rem;
}

.auth-art {
  width: 12.1429rem;
  height: 6.7857rem;
  margin-bottom: 0.5714rem;
}

.feature-pills {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 0.4286rem;
  margin: 0.4286rem 0 1.1429rem;
}

.feature-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.2857rem;
  padding: 0.2143rem 0.6429rem;
  border-radius: var(--radius-pill, 71.3571rem);
  background: var(--color-surface-alpha-16);
  border: 0.0714rem solid var(--color-surface-alpha-24);
  font-size: 0.7857rem;
  font-weight: 500;
}

.form-box {
  position: absolute;
  width: 50%;
  height: 100%;
  padding: 2.5rem;
  background: var(--color-white);
  transition: 0.6s ease-in-out 1.2s;
  z-index: 1;
  display: flex;
  align-items: center;
  overflow-y: auto;
}

.form-box.register {
  right: 0;
  opacity: 0;
  pointer-events: none;
  transition:
    right 0.6s cubic-bezier(0.77, 0, 0.18, 1) 0s,
    opacity 0.3s cubic-bezier(0.77, 0, 0.18, 1) 0.6s;
}

.form-box.login {
  right: 0;
  left: auto;
  opacity: 1;
  pointer-events: auto;
  transition:
    right 0.6s cubic-bezier(0.77, 0, 0.18, 1) 0s,
    opacity 0.3s cubic-bezier(0.77, 0, 0.18, 1) 0.6s;
}

.container.active .form-box.login {
  right: 50%;
  opacity: 0;
  pointer-events: none;
  transition:
    right 0.6s cubic-bezier(0.77, 0, 0.18, 1) 0s,
    opacity 0.3s cubic-bezier(0.77, 0, 0.18, 1) 0s;
}

.container.active .form-box.register {
  opacity: 1;
  pointer-events: auto;
  right: 50%;
  transition:
    right 0.6s cubic-bezier(0.77, 0, 0.18, 1) 0s,
    opacity 0.3s cubic-bezier(0.77, 0, 0.18, 1) 0.6s;
}

.toggle-box {
  position: absolute;
  width: 100%;
  height: 100%;
  top: 0;
  left: 0;
}

.toggle-box::before {
  content: '';
  position: absolute;
  left: -250%;
  width: 300%;
  height: 100%;
  background: var(--gradient-brand);
  border-radius: 10.7143rem;
  z-index: 2;
  transition: 1.8s ease-in-out;
}

.container.active .toggle-box::before {
  left: 50%;
}

.toggle-panel {
  position: absolute;
  width: 50%;
  height: 100%;
  color: var(--color-white);
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  z-index: 2;
  transition: 0.6s ease-in-out;
  text-align: center;
  padding: 1.7143rem 2rem;
}

.toggle-panel.toggle-left {
  left: 0;
  transition-delay: 1.2s;
}

.container.active .toggle-panel.toggle-left {
  left: -50%;
  transition-delay: 0.6s;
}

.toggle-panel.toggle-right {
  right: -50%;
  transition-delay: 0.6s;
}

.container.active .toggle-panel.toggle-right {
  right: 0;
  transition-delay: 1.2s;
}

.btn {
  width: 11.4286rem;
  height: 3.1429rem;
  background: transparent;
  border: 0.1429rem solid var(--color-white);
  color: var(--color-white);
  font-weight: 600;
  border-radius: 2.1429rem;
  cursor: pointer;
  transition: all 0.25s ease;
  margin-top: 0.3571rem;
}

.btn:hover {
  background: var(--color-white);
  color: var(--color-primary-600);
}

/* Mobile-first dedicated Auth shell (iPhone 5 320px -> iPhone 18 Pro Max 440px -> Tablet) */
.mobile-auth-shell {
  width: 100%;
  max-width: 30rem;
  margin: auto;
  padding-top: 2.5rem;
}

.mobile-auth-card {
  background: var(--color-white);
  border-radius: var(--radius-xl, 1.4286rem);
  overflow: hidden;
  box-shadow: 0 1rem 2.5rem var(--color-ink-alpha-12);
  border: 0.0714rem solid var(--color-slate-200);
}

.mobile-auth-hero {
  background: var(--gradient-brand);
  color: var(--color-white);
  padding: 1.3571rem 1.2857rem 1.1429rem;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.mobile-auth-brand {
  display: flex;
  align-items: center;
  gap: 0.8571rem;
}

.mobile-auth-logo {
  width: 3rem;
  height: 3rem;
  border-radius: var(--radius-md, 0.8571rem);
  background: var(--color-white);
  padding: 0.2857rem;
  object-fit: contain;
  flex-shrink: 0;
  box-shadow: var(--shadow-sm);
}

.mobile-auth-brand-text h1 {
  margin: 0;
  font-size: 1.2857rem;
  font-weight: 700;
  line-height: 1.2;
}

.mobile-auth-brand-text p {
  margin: 0.2143rem 0 0;
  font-size: 0.8571rem;
  opacity: 0.9;
}

.mobile-auth-tabs {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 0.2857rem;
  padding: 0.2857rem;
  border-radius: var(--radius-md, 0.8571rem);
  background: var(--color-surface-alpha-16);
}

.mobile-auth-tab {
  border: none;
  background: transparent;
  color: var(--color-white);
  font-weight: 600;
  font-size: 0.9286rem;
  padding: 0.5714rem 0.7143rem;
  border-radius: var(--radius-sm, 0.5714rem);
  cursor: pointer;
  transition: all 0.2s ease;
}

.mobile-auth-tab.is-active {
  background: var(--color-white);
  color: var(--color-primary-600);
  box-shadow: var(--shadow-xs);
}

.mobile-auth-body {
  padding: 1.4286rem 1.2857rem 1.7143rem;
}

@media (max-width: 22.4375rem) {
  .auth-bg {
    padding: calc(0.7143rem + var(--safe-top, 0rem)) 0.7143rem calc(0.7143rem + var(--safe-bottom, 0rem));
  }

  .mobile-auth-shell {
    padding-top: 2.2857rem;
  }

  .mobile-auth-hero {
    padding: 1rem 0.9286rem 0.8571rem;
    gap: 0.7857rem;
  }

  .mobile-auth-logo {
    width: 2.4286rem;
    height: 2.4286rem;
  }

  .mobile-auth-brand-text h1 {
    font-size: 1.1429rem;
  }

  .mobile-auth-body {
    padding: 1.0714rem 0.9286rem 1.2857rem;
  }
}

@media (max-height: 35.5rem) and (max-width: 48rem) {
  .mobile-auth-hero {
    padding: 0.8571rem 1rem;
    gap: 0.6429rem;
  }

  .mobile-auth-body {
    padding: 1rem;
  }
}
</style>
