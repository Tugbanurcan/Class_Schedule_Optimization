<template>
  <div class="space-y-3 max-w-sm">
    <div class="grid grid-cols-2 gap-3">
      <div class="bg-white border border-slate-200 rounded-xl p-4 text-center">
        <div class="w-10 h-10 rounded-xl mx-auto mb-3 flex items-center justify-center bg-amber-50">
          <FlaskConical class="w-5 h-5 text-amber-500" />
        </div>
        <div class="flex items-center justify-center gap-2 mb-2">
          <button
            @click="formData.rooms.lab_count = Math.max(0,(formData.rooms.lab_count||0)-1)"
            class="w-7 h-7 rounded-lg border border-slate-200 flex items-center justify-center text-slate-500 hover:bg-slate-50 transition-colors cursor-pointer font-bold text-base"
          >−</button>
          <span class="w-10 text-center text-2xl font-black text-slate-800 tabular-nums">{{ formData.rooms.lab_count || 0 }}</span>
          <button
            @click="formData.rooms.lab_count = (formData.rooms.lab_count||0)+1"
            class="w-7 h-7 rounded-lg border border-slate-200 flex items-center justify-center text-slate-500 hover:bg-slate-50 transition-colors cursor-pointer font-bold text-base"
          >+</button>
        </div>
        <p class="text-[11px] font-semibold text-slate-600">Laboratuvar</p>
      </div>

      <div class="bg-white border border-slate-200 rounded-xl p-4 text-center">
        <div class="w-10 h-10 rounded-xl mx-auto mb-3 flex items-center justify-center bg-teal-50">
          <DoorOpen class="w-5 h-5 text-teal-500" />
        </div>
        <div class="flex items-center justify-center gap-2 mb-2">
          <button
            @click="formData.rooms.class_count = Math.max(0,(formData.rooms.class_count||0)-1)"
            class="w-7 h-7 rounded-lg border border-slate-200 flex items-center justify-center text-slate-500 hover:bg-slate-50 transition-colors cursor-pointer font-bold text-base"
          >−</button>
          <span class="w-10 text-center text-2xl font-black text-slate-800 tabular-nums">{{ formData.rooms.class_count || 0 }}</span>
          <button
            @click="formData.rooms.class_count = (formData.rooms.class_count||0)+1"
            class="w-7 h-7 rounded-lg border border-slate-200 flex items-center justify-center text-slate-500 hover:bg-slate-50 transition-colors cursor-pointer font-bold text-base"
          >+</button>
        </div>
        <p class="text-[11px] font-semibold text-slate-600">Normal Derslik</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { FlaskConical, DoorOpen } from '@lucide/vue';

defineProps({
  formData: {
    type: Object,
    required: true,
  },
});
</script>