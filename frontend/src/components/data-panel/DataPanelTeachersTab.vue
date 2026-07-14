<template>
  <div class="space-y-2.5">
    <div
      v-for="(teacher, index) in formData.teachers"
      :key="'t-' + index"
      class="bg-white border border-slate-200 rounded-xl p-4 group hover:border-slate-300 hover:shadow-sm transition-all"
    >
      <div class="flex items-center gap-3 mb-3">
        <div
          class="w-9 h-9 rounded-xl flex items-center justify-center text-[12px] font-extrabold text-white shrink-0 select-none"
          :style="`background: ${avatarBg[index % avatarBg.length]};`"
        >
          {{ teacher.name ? teacher.name[0].toUpperCase() : '?' }}
        </div>
        <input
          v-model="teacher.name"
          type="text"
          class="flex-1 text-[14px] font-semibold text-slate-800 bg-transparent outline-none placeholder-slate-300"
          placeholder="Öğretmen adı..."
        />
        <button
          @click="formData.teachers.splice(index, 1)"
          class="opacity-0 group-hover:opacity-100 w-7 h-7 flex items-center justify-center rounded-lg text-slate-300 hover:text-red-400 hover:bg-red-50 transition-all cursor-pointer"
        >
          <Trash2 class="w-3.5 h-3.5" />
        </button>
      </div>

      <div class="grid grid-cols-2 gap-3">
        <div>
          <label class="text-[10px] font-bold text-slate-400 uppercase tracking-widest block mb-1.5">İZİN Günü</label>
          <select
            v-model="teacher.off_day"
            class="w-full border border-slate-200 rounded-lg px-2.5 py-1.5 text-[12px] text-slate-700 outline-none transition-colors"
            style="background: #f8fafc;"
            @focus="e => e.target.style.borderColor='#14b8a6'"
            @blur="e => e.target.style.borderColor='#e2e8f0'"
          >
            <option value="">İzin günü yok</option>
            <option v-for="day in days" :key="day" :value="day">{{ day }}</option>
          </select>
        </div>

        <div class="relative">
          <label class="text-[10px] font-bold text-slate-400 uppercase tracking-widest block mb-1.5">Uzmanlık</label>
          <button
            type="button"
            @click.stop="openSkillsDropdown = openSkillsDropdown === index ? null : index"
            class="w-full border border-slate-200 rounded-lg px-2.5 py-1.5 text-[12px] text-left flex items-center justify-between gap-1 outline-none cursor-pointer transition-colors"
            :style="openSkillsDropdown === index
              ? 'background:#f0fdfa; border-color:#14b8a6;'
              : 'background:#f8fafc;'"
            @mouseenter="e => { if(openSkillsDropdown !== index) e.currentTarget.style.borderColor='#cbd5e1'; }"
            @mouseleave="e => { if(openSkillsDropdown !== index) e.currentTarget.style.borderColor='#e2e8f0'; }"
          >
            <span v-if="teacher.skills.length" class="text-slate-700 truncate font-medium">{{ teacher.skills.join(', ') }}</span>
            <span v-else class="text-slate-400">Seçin...</span>
            <ChevronDown class="w-3 h-3 text-slate-400 shrink-0 transition-transform" :class="openSkillsDropdown === index ? 'rotate-180' : ''" />
          </button>

          <div
            v-if="openSkillsDropdown === index"
            class="absolute z-50 top-full left-0 mt-1 w-full bg-white border border-slate-200 rounded-xl shadow-xl py-1.5 max-h-44 overflow-y-auto"
            @click.stop
          >
            <p v-if="!availableCourseNames.length" class="px-3 py-2 text-[11px] text-slate-400 italic">Önce ders ekleyin</p>
            <label
              v-for="cName in availableCourseNames"
              :key="cName"
              class="flex items-center gap-2.5 px-3 py-2 hover:bg-teal-50 cursor-pointer transition-colors"
            >
              <div
                class="w-4 h-4 rounded border-2 flex items-center justify-center shrink-0 transition-all"
                :style="teacher.skills.includes(cName)
                  ? 'background:#0d9488; border-color:#0d9488;'
                  : 'border-color:#cbd5e1;'"
                @click="toggleSkill(teacher, cName)"
              >
                <Check v-if="teacher.skills.includes(cName)" class="w-2.5 h-2.5 text-white" />
              </div>
              <span class="text-[12px] text-slate-700">{{ cName }}</span>
            </label>
          </div>
        </div>
      </div>
    </div>

    <button
      @click="formData.teachers.push({ name: '', skills: [], off_day: days[0] || 'Pazartesi' })"
      class="w-full py-3 border-2 border-dashed rounded-xl text-[13px] font-medium transition-all flex items-center justify-center gap-2 cursor-pointer"
      style="border-color:#e2e8f0; color:#94a3b8;"
      @mouseenter="e => { e.currentTarget.style.borderColor='#14b8a6'; e.currentTarget.style.color='#0d9488'; e.currentTarget.style.background='#f0fdfa'; }"
      @mouseleave="e => { e.currentTarget.style.borderColor='#e2e8f0'; e.currentTarget.style.color='#94a3b8'; e.currentTarget.style.background=''; }"
    >
      <Plus class="w-4 h-4" /> Öğretmen ekle
    </button>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import { Trash2, Check, ChevronDown, Plus } from '@lucide/vue';

const props = defineProps({
  formData: {
    type: Object,
    required: true,
  },
  days: {
    type: Array,
    required: true,
  },
  availableCourseNames: {
    type: Array,
    required: true,
  },
  avatarBg: {
    type: Array,
    required: true,
  },
});

const openSkillsDropdown = ref(null);

const toggleSkill = (teacher, name) => {
  const i = teacher.skills.indexOf(name);
  if (i === -1) teacher.skills.push(name);
  else teacher.skills.splice(i, 1);
};

const closeDropdowns = () => {
  openSkillsDropdown.value = null;
};

onMounted(() => document.addEventListener('click', closeDropdowns));
onUnmounted(() => document.removeEventListener('click', closeDropdowns));
</script>