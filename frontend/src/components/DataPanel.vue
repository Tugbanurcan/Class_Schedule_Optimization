<template>
  <Teleport to="body">
    <Transition name="panel-overlay">
      <div v-if="modelValue" class="fixed inset-0 z-200 flex">
        <div
          class="absolute inset-0"
          style="background: rgba(2,6,23,0.55);"
          @click="$emit('update:modelValue', false)"
        />

        <div
          class="panel-slide relative ml-auto h-full flex flex-col"
          style="width: min(860px, 95vw); box-shadow: -12px 0 48px rgba(0,0,0,0.25);"
        >
          <div class="flex flex-1 overflow-hidden">
            <DataPanelSidebar
              :tabs="tabs"
              :active-tab="activeTab"
              :validation-errors="validationErrors"
              :tab-counts="tabCounts"
              @change-tab="activeTab = $event"
              @apply="handleApply"
            />

            <div class="flex flex-1 flex-col" style="background: #f8fafc;">
              <DataPanelHeader
                :active-tab-label="activeTabLabel"
                :subtitle="activeTabSubtitle"
                @close="$emit('update:modelValue', false)"
              />

              <div class="flex-1 overflow-y-auto p-5" style="border-left: 1px solid #e2e8f0;">
                <DataPanelCoursesTab v-if="activeTab === 'courses'" :form-data="formData" />
                <DataPanelTeachersTab
                  v-else-if="activeTab === 'teachers'"
                  :form-data="formData"
                  :days="days"
                  :available-course-names="availableCourseNames"
                  :avatar-bg="avatarBg"
                />
                <DataPanelClassesTab
                  v-else-if="activeTab === 'classes'"
                  :form-data="formData"
                  :max-weekly-hours="maxWeeklyHours"
                />
                <DataPanelRoomsTab v-else-if="activeTab === 'rooms'" :form-data="formData" />
                <DataPanelConstraintsTab v-else-if="activeTab === 'constraints'" :form-data="formData" />
              </div>
            </div>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { ref, computed, watch } from 'vue';
import {
  BookOpen,
  GraduationCap,
  DoorOpen,
  Zap,
  Users,
} from '@lucide/vue';

import DataPanelSidebar from './data-panel/DataPanelSidebar.vue';
import DataPanelHeader from './data-panel/DataPanelHeader.vue';
import DataPanelCoursesTab from './data-panel/DataPanelCoursesTab.vue';
import DataPanelTeachersTab from './data-panel/DataPanelTeachersTab.vue';
import DataPanelClassesTab from './data-panel/DataPanelClassesTab.vue';
import DataPanelRoomsTab from './data-panel/DataPanelRoomsTab.vue';
import DataPanelConstraintsTab from './data-panel/DataPanelConstraintsTab.vue';

const props = defineProps({
  modelValue:  { type: Boolean, required: true },
  formData:    { type: Object,  required: true },
  initialTab:  { type: String,  default: '' },
});

const emit = defineEmits(['update:modelValue', 'apply']);

const activeTab = ref('courses');


watch(
  [() => props.modelValue, () => props.initialTab],
  ([isOpen, tab]) => {
    if (isOpen && tab && tab.trim() !== '') {
      activeTab.value = tab;
    }
  }
);

const maxWeeklyHours = computed(() => {
  const daily = Number(props.formData.daily_hours) || 8;
  const daysCount = props.formData.working_days ? props.formData.working_days.length : 5;
  const lunchDeducted = (props.formData.constraints?.lunch_break_enabled && daily > 5) ? 1 : 0;
  return Math.max(0, daily - lunchDeducted) * daysCount;
});

const days = computed(() =>
  props.formData.working_days && props.formData.working_days.length
    ? props.formData.working_days
    : ['Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma']
);


const avatarBg = ['#0891b2', '#16a34a', '#d97706', '#9333ea', '#dc2626', '#0d9488'];

const tabs = [
  { id: 'courses',  label: 'Dersler',      icon: BookOpen      },
  { id: 'teachers', label: 'Öğretmenler',  icon: Users         },
  { id: 'classes',  label: 'Sınıflar',     icon: GraduationCap },
  { id: 'rooms',    label: 'Odalar',       icon: DoorOpen      },
  { id: 'constraints', label: 'Kısıtlamalar', icon: Zap         }, 
];


const availableCourseNames = computed(() =>
  props.formData.courses.map(c => c.name).filter(Boolean)
);

const activeTabLabel = computed(() => tabs.find(t => t.id === activeTab.value)?.label || '');

const activeTabSubtitle = computed(() => {
  if (activeTab.value === 'courses') {
    return `${props.formData.courses.length} ders · Lab gerektirenleri işaretleyin`;
  }

  if (activeTab.value === 'teachers') {
    return `${props.formData.teachers.length} öğretmen`;
  }

  if (activeTab.value === 'classes') {
    const lunchNote = (props.formData.constraints?.lunch_break_enabled && Number(props.formData.daily_hours) > 5)
      ? ' (öğle arası düşüldü)'
      : '';
    return `${props.formData.classes.length} sınıf · Kullanılabilir haftalık: maks. ${maxWeeklyHours.value} saat${lunchNote}`;
  }

  if (activeTab.value === 'rooms') {
    return `toplam ${(props.formData.rooms.lab_count || 0) + (props.formData.rooms.class_count || 0)} oda`;
  }

  return 'Kısıtlamaları düzenleyin';
});

const getClassTotalHours = (cls) => {
  const activeCourseNames = props.formData.courses.map(c => c.name).filter(Boolean);
  return Object.entries(cls.requirements || {}).reduce((sum, [cname, h]) => {
    if (activeCourseNames.includes(cname)) {
      return sum + (Number(h) || 0);
    }
    return sum;
  }, 0);
};

const tabCounts = computed(() => ({
  courses: props.formData.courses.length,
  teachers: props.formData.teachers.length,
  classes: props.formData.classes.length,
  rooms: (props.formData.rooms.lab_count || 0) + (props.formData.rooms.class_count || 0),
  constraints: (() => {
    const c = props.formData.constraints || {};
    const boolFlags = ['lab_requirement', 'teacher_off_day', 'no_all_teachers_same_day_off', 'lunch_break_enabled', 'max_daily_hours_enabled'];
    const activeCount = boolFlags.filter(k => c[k]).length;
    const modeActive = c.consecutive_hours_mode && c.consecutive_hours_mode !== 'disabled' ? 1 : 0;
    return activeCount + modeActive;
  })(),
}));

const validationErrors = computed(() => {
  const errors = [];
  const daily = Number(props.formData.daily_hours) || 8;
  const daysCount = props.formData.working_days ? props.formData.working_days.length : 5;
  const lunchDeducted = (props.formData.constraints?.lunch_break_enabled && daily > 5) ? 1 : 0;
  const effectiveDaily = Math.max(1, daily - lunchDeducted);
  const maxLimit = effectiveDaily * daysCount;

  
  if (daysCount === 0) {
    errors.push('En az 1 çalışma günü seçmelisiniz.');
  }

  
  if (daily < 1) {
    errors.push('Günlük ders saati en az 1 olmalıdır.');
  }


  props.formData.classes.forEach(cls => {
    const total = getClassTotalHours(cls);
    if (total > maxLimit) {
      errors.push(`"${cls.name}" sınıfının toplam ders saati (${total}), haftalık kullanılabilir limit olan ${maxLimit} saati aşıyor. Dersleri azaltın veya ders saatini artırın.`);
    }
  });

  
  const courseNamesWithHours = new Set();
  props.formData.classes.forEach(cls => {
    Object.entries(cls.requirements || {}).forEach(([courseName, hours]) => {
      if (Number(hours) > 0) courseNamesWithHours.add(courseName);
    });
  });
  courseNamesWithHours.forEach(courseName => {
    const qualified = props.formData.teachers.filter(t => t.skills && t.skills.includes(courseName));
    if (qualified.length === 0) {
      errors.push(`"${courseName}" dersini verebilecek öğretmen tanımlanmamış. Öğretmenler sekmesinden uzmanlık ekleyin.`);
    }
  });

  // Odalar Kapsamlı Kontrolleri
  let totalNormalHours = 0;
  let totalLabHours = 0;
  let needsNormalRoom = false;
  let needsLabRoom = false;

  props.formData.classes.forEach(cls => {
    Object.entries(cls.requirements || {}).forEach(([courseName, hours]) => {
      const val = Number(hours) || 0;
      if (val > 0) {
        const courseDef = props.formData.courses.find(c => c.name === courseName);
        if (courseDef) {
          if (courseDef.is_lab_required) {
            totalLabHours += val;
            needsLabRoom = true;
          } else {
            totalNormalHours += val;
            needsNormalRoom = true;
          }
        }
      }
    });
  });

  const labCount = Number(props.formData.rooms?.lab_count) || 0;
  const classCount = Number(props.formData.rooms?.class_count) || 0;

  if (needsNormalRoom && classCount === 0) {
    errors.push('normal sınıf dersleri bulunuyor, ancak hiç "Normal Derslik" tanımlanmamış. En az 1 normal derslik ekleyin.');
  }
  if (needsLabRoom && labCount === 0) {
    errors.push('Laboratuvar gerektiren dersler bulunuyor, ancak hiç "Laboratuvar" tanımlanmamış. En az 1 laboratuvar ekleyin.');
  }

 
  const weeklySlotLimit = effectiveDaily * daysCount;
  const maxNormalCapacity = classCount * weeklySlotLimit;
  const maxLabCapacity = labCount * weeklySlotLimit;

  if (classCount > 0 && totalNormalHours > maxNormalCapacity) {
    errors.push(`Tanımlanan Normal Derslik kapasitesi yetersiz. Sınıfların toplam normal ders saati (${totalNormalHours}), mevcut odaların haftalık maksimum ders verme kapasitesini (${maxNormalCapacity} saat-derslik) aşıyor. Oda sayısını artırın veya ders saatlerini azaltın.`);
  }
  if (labCount > 0 && totalLabHours > maxLabCapacity) {
    errors.push(`Tanımlanan Laboratuvar kapasitesi yetersiz. Sınıfların toplam laboratuvar ders saati (${totalLabHours}), mevcut laboratuvarların haftalık maksimum ders verme kapasitesini (${maxLabCapacity} saat-lab) aşıyor. Laboratuvar sayısını artırın veya ders saatlerini azaltın.`);
  }

  return errors;
});


const toggleSkill = (teacher, name) => {
  const i = teacher.skills.indexOf(name);
  if (i === -1) teacher.skills.push(name);
  else teacher.skills.splice(i, 1);
};


const handleApply = () => {
  if (validationErrors.value.length > 0) return;
  emit('apply');
};
</script>

<style scoped>
.panel-overlay-enter-active,
.panel-overlay-leave-active { transition: opacity 0.22s ease; }
.panel-overlay-enter-from,
.panel-overlay-leave-to    { opacity: 0; }

.panel-overlay-enter-active .panel-slide,
.panel-overlay-leave-active .panel-slide { transition: transform 0.3s cubic-bezier(0.4,0,0.2,1); }
.panel-overlay-enter-from .panel-slide,
.panel-overlay-leave-to   .panel-slide  { transform: translateX(100%); }

input[type=number]::-webkit-inner-spin-button,
input[type=number]::-webkit-outer-spin-button { -webkit-appearance: none; margin: 0; }
input[type=number] { appearance: textfield; -moz-appearance: textfield; }
</style>
