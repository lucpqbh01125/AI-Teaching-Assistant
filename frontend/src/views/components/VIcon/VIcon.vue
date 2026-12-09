<template>
  <component
    :is="lucideComponent"
    v-if="lucideComponent"
    class="ui-icon ui-icon--svg"
    :class="{ 'ui-icon--spin': spin }"
    :style="iconStyle"
    :stroke-width="1.85"
    :aria-label="title || undefined"
    :aria-hidden="!title"
  />
  <span
    v-else
    class="ui-icon material-symbols-outlined"
    :class="{
      'ui-icon--spin': spin,
      'material-symbols-outlined--filled': filled,
    }"
    :style="iconStyle"
    :title="title || undefined"
    aria-hidden="true"
  >
    {{ icon }}
  </span>
</template>

<script setup>
import { computed } from 'vue'
import {
  AlertCircle,
  ArrowDownUp,
  BadgeCheck,
  BarChart3,
  Bell,
  Bot,
  Briefcase,
  Calendar,
  CalendarClock,
  CalendarDays,
  CalendarX2,
  Check,
  CheckCircle2,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  ChevronUp,
  Clock,
  CloudUpload,
  Copy,
  Cpu,
  Download,
  ExternalLink,
  Eye,
  EyeOff,
  File,
  FileText,
  Filter,
  Flag,
  Folder,
  GraduationCap,
  HardDrive,
  HelpCircle,
  History,
  Home,
  Info,
  Languages,
  LayoutGrid,
  List,
  Loader2,
  LogOut,
  Mail,
  MailCheck,
  MapPin,
  Megaphone,
  Menu,
  Moon,
  Pencil,
  Phone,
  Plus,
  Rocket,
  Search,
  Send,
  Settings,
  ShieldCheck,
  Sparkles,
  Sun,
  Trash2,
  TrendingDown,
  TrendingUp,
  Upload,
  User,
  UserCircle2,
  UserCog,
  Wrench,
  X,
} from 'lucide-vue-next'

const LUCIDE_ICON_MAP = Object.freeze({
  home: Home,
  description: FileText,
  calendar_month: CalendarDays,
  monitoring: BarChart3,
  delete: Trash2,
  delete_outline: Trash2,
  delete_forever: Trash2,
  delete_sweep: Trash2,
  help: HelpCircle,
  settings: Settings,
  logout: LogOut,
  menu: Menu,
  close: X,
  chevron_left: ChevronLeft,
  chevron_right: ChevronRight,
  expand_less: ChevronUp,
  expand_more: ChevronDown,
  translate: Languages,
  light_mode: Sun,
  dark_mode: Moon,
  notifications: Bell,
  campaign: Megaphone,
  event_upcoming: CalendarClock,
  mark_chat_read: MailCheck,
  smart_toy: Bot,
  send: Send,
  person: User,
  account_circle: UserCircle2,
  mail: Mail,
  visibility: Eye,
  visibility_off: EyeOff,
  edit: Pencil,
  add: Plus,
  filter_list: Filter,
  sort: ArrowDownUp,
  folder: Folder,
  draft: File,
  download: Download,
  upload_file: Upload,
  history: History,
  search: Search,
  info: Info,
  content_copy: Copy,
  check: Check,
  memory: Cpu,
  schedule: Clock,
  location_on: MapPin,
  event_busy: CalendarX2,
  event: Calendar,
  quiz: HelpCircle,
  article: FileText,
  rocket_launch: Rocket,
  manage_accounts: UserCog,
  build: Wrench,
  shield_lock: ShieldCheck,
  report: Flag,
  error_outline: AlertCircle,
  progress_activity: Loader2,
  grid_view: LayoutGrid,
  view_list: List,
  cloud_upload: CloudUpload,
  check_circle: CheckCircle2,
  auto_awesome: Sparkles,
  hard_drive: HardDrive,
  trending_up: TrendingUp,
  trending_down: TrendingDown,
  open_in_new: ExternalLink,
  call: Phone,
  school: GraduationCap,
  work_outline: Briefcase,
  badge: BadgeCheck,
})

const props = defineProps({
  icon: { type: String, required: true },
  size: { type: String, default: '1.15rem' },
  color: { type: String, default: 'currentColor' },
  spin: { type: Boolean, default: false },
  filled: { type: Boolean, default: false },
  title: { type: String, default: '' },
})

const lucideComponent = computed(() => LUCIDE_ICON_MAP[props.icon] || null)

const iconStyle = computed(() => ({
  fontSize: props.size,
  color: props.color,
  width: props.size,
  height: props.size,
}))
</script>

<style scoped>
.ui-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  line-height: 1;
  user-select: none;
}

.ui-icon--spin {
  animation: ui-icon-spin 0.9s linear infinite;
}

@keyframes ui-icon-spin {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}
</style>
