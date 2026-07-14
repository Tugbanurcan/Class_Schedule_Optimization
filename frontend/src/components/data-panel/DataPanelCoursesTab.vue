<template>
  <div class="space-y-1.5">
    <div
      v-for="(course, index) in formData.courses"
      :key="'c-' + index"
      class="flex items-center gap-3 px-3.5 py-2.5 rounded-xl bg-white border group transition-all"
      :class="course.is_lab_required
        ? 'border-amber-200 shadow-sm'
        : 'border-slate-200 hover:border-slate-300'"
    >
      <div
        class="w-8 h-8 rounded-lg flex items-center justify-center shrink-0"
        :class="course.is_lab_required ? 'bg-amber-50' : 'bg-slate-50'"
      >
        <FlaskConical v-if="course.is_lab_required" class="w-4 h-4 text-amber-500" />
        <BookOpen v-else class="w-4 h-4 text-slate-400" />
      </div>

      <input
        v-model="course.name"
        type="text"
        class="flex-1 bg-transparent text-[13px] font-medium text-slate-800 outline-none placeholder-slate-300"
        placeholder="Ders adı..."
      />

      <div class="flex items-center gap-2 shrink-0">
        <span class="text-[11px] font-medium" :class="course.is_lab_required ? 'text-amber-500' : 'text-slate-400'">
          {{ course.is_lab_required ? 'Laboratuvar' : 'Derslik' }}
        </span>
        <button
          @click="course.is_lab_required = !course.is_lab_required"
          class="relative w-9 h-5 rounded-full transition-all duration-200 shrink-0 cursor-pointer"
          :style="course.is_lab_required ? 'background:#f59e0b;' : 'background:#cbd5e1;'"
        >
          <span
            class="absolute top-0.5 w-4 h-4 bg-white rounded-full shadow transition-transform duration-200"
            :style="course.is_lab_required ? 'transform:translateX(16px)' : 'transform:translateX(2px)'"
          />
        </button>
      </div>

      <button
        @click="formData.courses.splice(index, 1)"
        class="opacity-0 group-hover:opacity-100 w-7 h-7 flex items-center justify-center rounded-lg transition-all cursor-pointer text-slate-300 hover:text-red-400 hover:bg-red-50"
      >
        <Trash2 class="w-3.5 h-3.5" />
      </button>
    </div>

    <button
      @click="formData.courses.push({ name: '', is_lab_required: false })"
      class="w-full py-3 border-2 border-dashed rounded-xl text-[13px] font-medium transition-all flex items-center justify-center gap-2 cursor-pointer"
      style="border-color:#e2e8f0; color:#94a3b8;"
      @mouseenter="e => { e.currentTarget.style.borderColor='#14b8a6'; e.currentTarget.style.color='#0d9488'; e.currentTarget.style.background='#f0fdfa'; }"
      @mouseleave="e => { e.currentTarget.style.borderColor='#e2e8f0'; e.currentTarget.style.color='#94a3b8'; e.currentTarget.style.background=''; }"
    >
      <Plus class="w-4 h-4" /> Ders ekle
    </button>
  </div>
</template>

<script setup>
import { BookOpen, FlaskConical, Trash2, Plus } from '@lucide/vue';

defineProps({
  formData: {
    type: Object,
    required: true,
  },
});
</script>