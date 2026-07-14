<template>
  <div class="space-y-3">
    <div
      v-for="(cls, index) in formData.classes"
      :key="'cl-' + index"
      class="border rounded-xl overflow-hidden bg-white group transition-all"
      :class="getClassTotalHours(cls) > maxWeeklyHours ? 'border-red-200 shadow-sm' : 'border-slate-200'"
    >
      <div
        class="px-4 py-3 border-b"
        :class="getClassTotalHours(cls) > maxWeeklyHours ? 'border-red-100 bg-red-50' : 'border-slate-100 bg-slate-50'"
      >
        <div class="flex items-center gap-2.5 mb-2">
          <input
            v-model="cls.name"
            type="text"
            class="flex-1 bg-transparent text-[13px] font-semibold text-slate-800 outline-none placeholder-slate-300"
            placeholder="Sınıf adı..."
          />
          <div class="flex items-center gap-2 shrink-0">
            <div class="w-20 h-1.5 rounded-full overflow-hidden bg-slate-200">
              <div
                class="h-full rounded-full transition-all duration-300"
                :class="getClassTotalHours(cls) > maxWeeklyHours ? 'bg-red-400' : getClassTotalHours(cls) >= maxWeeklyHours - 5 ? 'bg-amber-400' : 'bg-teal-400'"
                :style="`width: ${Math.min(100, getClassTotalHours(cls)/maxWeeklyHours*100)}%`"
              />
            </div>
            <span
              class="text-[11px] font-bold tabular-nums"
              :class="getClassTotalHours(cls) > maxWeeklyHours ? 'text-red-500' : getClassTotalHours(cls) >= maxWeeklyHours - 5 ? 'text-amber-500' : 'text-slate-400'"
            >{{ getClassTotalHours(cls) }}/{{ maxWeeklyHours }}</span>
            <AlertTriangle v-if="getClassTotalHours(cls) > maxWeeklyHours" class="w-3.5 h-3.5 text-red-400" />
          </div>
          <button
            @click="formData.classes.splice(index, 1)"
            class="opacity-0 group-hover:opacity-100 w-6 h-6 flex items-center justify-center rounded-lg text-slate-300 hover:text-red-400 hover:bg-red-50 transition-all cursor-pointer"
          >
            <Trash2 class="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      <div v-if="getClassTotalHours(cls) > maxWeeklyHours" class="px-4 py-1.5 text-[10px] font-semibold text-red-500 bg-red-50 border-b border-red-100">
        ⚠ {{ getClassTotalHours(cls) - maxWeeklyHours }} saat fazla — haftalık limit aşıldı, program oluşturulamaz
      </div>

      <div class="p-3.5">
        <p v-if="!activeCourseNames.length" class="text-[11px] text-slate-400 italic">Önce "Dersler" sekmesinden ders ekleyin.</p>
        <div v-else class="grid grid-cols-3 gap-2">
          <div
            v-for="course in activeCourseNames"
            :key="course"
            class="flex items-center justify-between border rounded-lg px-2.5 py-2 transition-colors"
            :style="(cls.requirements[course]||0) > 0
              ? 'background:#f0fdfa; border-color:#99f6e4;'
              : 'background:#f8fafc; border-color:#e2e8f0;'"
          >
            <span class="text-[11px] text-slate-600 font-medium truncate mr-1.5" style="max-width:60px;">{{ course }}</span>
            <input
              v-model.number="cls.requirements[course]"
              type="number" min="0"
              class="w-9 text-center text-[12px] font-bold border rounded-md py-0.5 outline-none bg-white transition-colors"
              :style="(cls.requirements[course]||0) > 0 ? 'color:#0f766e; border-color:#5eead4;' : 'color:#94a3b8; border-color:#e2e8f0;'"
            />
          </div>
        </div>
      </div>
    </div>

    <button
      @click="formData.classes.push({ name: '', requirements: {} })"
      class="w-full py-3 border-2 border-dashed rounded-xl text-[13px] font-medium transition-all flex items-center justify-center gap-2 cursor-pointer"
      style="border-color:#e2e8f0; color:#94a3b8;"
      @mouseenter="e => { e.currentTarget.style.borderColor='#14b8a6'; e.currentTarget.style.color='#0d9488'; e.currentTarget.style.background='#f0fdfa'; }"
      @mouseleave="e => { e.currentTarget.style.borderColor='#e2e8f0'; e.currentTarget.style.color='#94a3b8'; e.currentTarget.style.background=''; }"
    >
      <Plus class="w-4 h-4" /> Sınıf ekle
    </button>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { AlertTriangle, Trash2, Plus } from '@lucide/vue';

const props = defineProps({
  formData: {
    type: Object,
    required: true,
  },
  maxWeeklyHours: {
    type: Number,
    required: true,
  },
});

const activeCourseNames = computed(() => props.formData.courses.map(c => c.name).filter(Boolean));

const getClassTotalHours = (cls) => {
  return Object.entries(cls.requirements || {}).reduce((sum, [cname, h]) => {
    if (activeCourseNames.value.includes(cname)) {
      return sum + (Number(h) || 0);
    }
    return sum;
  }, 0);
};
</script>