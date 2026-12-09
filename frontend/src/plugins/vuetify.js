import 'vuetify/styles'
import { h } from 'vue'
import { createVuetify } from 'vuetify'
import {
  AlertCircle,
  AlertTriangle,
  Calendar,
  Check,
  CheckCircle2,
  CheckSquare,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  ChevronUp,
  ChevronsLeft,
  ChevronsRight,
  Circle,
  CircleDot,
  Info,
  Loader2,
  Menu,
  MinusSquare,
  Paperclip,
  Plus,
  Square,
  X,
  XCircle,
} from 'lucide-vue-next'
import { VUETIFY_DARK_THEME_COLORS, VUETIFY_THEME_COLORS } from '@/assets/base/colors'
import { STORAGE_KEYS } from '@/constants'
import { StorageService } from '@/services/storage.service'

const VUETIFY_LUCIDE_ALIASES = Object.freeze({
  collapse: ChevronUp,
  complete: Check,
  cancel: XCircle,
  close: X,
  delete: XCircle,
  clear: XCircle,
  success: CheckCircle2,
  info: Info,
  warning: AlertTriangle,
  error: AlertCircle,
  prev: ChevronLeft,
  next: ChevronRight,
  checkboxOn: CheckSquare,
  checkboxOff: Square,
  checkboxIndeterminate: MinusSquare,
  delimiter: Circle,
  sortAsc: ChevronUp,
  sortDesc: ChevronDown,
  expand: ChevronDown,
  menu: Menu,
  subgroup: ChevronDown,
  dropdown: ChevronDown,
  radioOn: CircleDot,
  radioOff: Circle,
  edit: Plus,
  ratingEmpty: Circle,
  ratingFull: CircleDot,
  ratingHalf: CircleDot,
  loading: Loader2,
  first: ChevronsLeft,
  last: ChevronsRight,
  unfold: ChevronDown,
  file: Paperclip,
  plus: Plus,
  minus: MinusSquare,
  calendar: Calendar,
})

const lucideIconSet = {
  component: (props) => {
    const iconComp =
      typeof props.icon === 'string'
        ? VUETIFY_LUCIDE_ALIASES[props.icon] || Circle
        : props.icon || Circle
    return h(iconComp, {
      class: 'v-icon__svg',
      width: '1em',
      height: '1em',
      'stroke-width': 1.85,
      'aria-hidden': 'true',
    })
  },
}

const savedTheme = StorageService.get(STORAGE_KEYS.THEME) === 'dark' ? 'dark' : 'light'

export const vuetify = createVuetify({
  theme: {
    defaultTheme: savedTheme,
    themes: {
      light: {
        dark: false,
        colors: VUETIFY_THEME_COLORS,
      },
      dark: {
        dark: true,
        colors: VUETIFY_DARK_THEME_COLORS,
      },
    },
  },
  icons: {
    defaultSet: 'lucide',
    aliases: VUETIFY_LUCIDE_ALIASES,
    sets: { lucide: lucideIconSet },
  },
})

export default vuetify
