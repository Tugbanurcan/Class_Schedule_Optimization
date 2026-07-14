<template>
  <div class="space-y-4">
    
    <div v-if="scheduleEntries.length > 0" class="flex flex-wrap gap-3">
      <div class="flex items-center gap-2 px-3 py-2 bg-white rounded-xl border border-slate-200 shadow-xs text-xs">
        <span class="w-2 h-2 rounded-full bg-indigo-500"></span>
        <span class="font-semibold text-slate-700">{{ totalSlotsFilled }} ders yerleştirildi</span>
      </div>
      <div v-for="cls in uniqueClasses" :key="cls" class="flex items-center gap-2 px-3 py-2 bg-white rounded-xl border border-slate-200 shadow-xs text-xs">
        <span class="w-2 h-2 rounded-full bg-teal-500"></span>
        <span class="font-semibold text-slate-600">{{ cls }}: {{ classCount(cls) }} saat</span>
      </div>
    </div>

    <!-- Program Tablosu -->
    <div class="relative overflow-hidden rounded-xl border border-slate-200 bg-white shadow-xs">
      <div class="overflow-x-auto">
        <table class="w-full border-collapse text-left text-sm text-slate-600">
          <thead>
            <tr class="border-b border-slate-200 bg-slate-50 text-slate-700 font-semibold">
              <th class="p-3.5 font-bold text-slate-500 text-xs uppercase tracking-wider w-24 text-center border-r border-slate-200">
                Saat
              </th>
              <th 
                v-for="day in days" 
                :key="day" 
                class="p-3.5 font-bold text-center text-xs uppercase tracking-wider"
              >
                {{ day }}
              </th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-200/80">
            <tr 
              v-for="hour in hours" 
              :key="hour" 
              class="hover:bg-slate-50/30 transition-colors duration-100"
              :class="isLunchBreak(hour) ? 'bg-amber-50/40' : ''"
            >
              
              <td class="p-3 font-medium text-slate-500 bg-slate-50/50 text-center select-none border-r border-slate-200">
                <span class="block text-slate-800 text-xs font-bold">{{ hour }}. Ders</span>
                <span v-if="isLunchBreak(hour)" class="text-[9px] text-amber-600 font-semibold">☀ Öğle Arası</span>
                <span v-else class="text-[9px] text-slate-400 font-normal">Saat</span>
              </td>
              
              <td v-for="day in days" :key="day" class="p-2 text-center align-top" :style="mode === 'all_classes' ? 'min-width:220px' : 'min-width:180px'">
                <div v-if="getLessonsForCell(day, hour).length > 0" class="flex flex-col gap-1.5">
                  <CourseCard 
                    v-for="lesson in getLessonsForCell(day, hour)"
                    :key="lesson.class + '-' + lesson.course + '-' + lesson.teacher"
                    :lesson="lesson"
                    :show-class="mode !== 'class'"
                  />
                </div>
                
                <div v-else-if="isLunchBreak(hour)" class="py-6 text-amber-500 text-[10px] font-semibold flex items-center justify-center gap-1.5 select-none">
                  <Coffee class="w-3.5 h-3.5" />
                  <span>Öğle Molası</span>
                </div>
                <div v-else class="py-8 text-slate-400 text-xs border border-dashed border-slate-200 bg-slate-50/30 rounded-lg flex items-center justify-center select-none">
                  Boş
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { Coffee } from '@lucide/vue';
import CourseCard from './CourseCard.vue';

const props = defineProps({
  scheduleEntries: {
    type: Array,
    required: true
  },
  mode: {
    type: String,
    default: 'class'
  },
  selectedClass: {
    type: String,
    default: ''
  },
  selectedTeacher: {
    type: String,
    default: ''
  },
  days: {
    type: Array,
    default: () => ['Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma']
  },
  dailyHours: {
    type: Number,
    default: 8
  }
});

const hours = computed(() => {
  const count = Number(props.dailyHours) || 8;
  return Array.from({ length: count }, (_, i) => i + 1);
});

const isLunchBreak = (hour) => {
  if (Number(props.dailyHours) <= 5) return false;
  if (hour !== 4) return false;
  // O saatte herhangi bir ders var mı kontrol et
  const hasLesson = props.scheduleEntries.some(entry => entry.time.includes(`Saat ${hour}`));
  return !hasLesson;
};

const getLessonsForCell = (day, hour) => {
  const targetTime = `${day} - Saat ${hour}`;
  const cellEntries = props.scheduleEntries.filter(entry => entry.time === targetTime);
  
  if (props.mode === 'class') {
    return cellEntries.filter(entry => entry.class === props.selectedClass);
  } else if (props.mode === 'teacher') {
    return cellEntries.filter(entry => entry.teacher === props.selectedTeacher);
  } else if (props.mode === 'all_classes') {
    return cellEntries;
  }
  return [];
};

// İstatistik hesaplamaları
const totalSlotsFilled = computed(() => props.scheduleEntries.length);

const uniqueClasses = computed(() => {
  return [...new Set(props.scheduleEntries.map(e => e.class))].sort();
});

const classCount = (cls) => {
  return props.scheduleEntries.filter(e => e.class === cls).length;
};
</script>
