<template>
  <div class="shrink-0 flex items-center justify-between px-5 py-3" style="background: white; border-bottom: 1px solid #e2e8f0; border-left: 1px solid #e2e8f0;">
    <div>
      <h3 class="text-[13px] font-semibold text-slate-800">
        {{ activeTabLabel }}
      </h3>
      <p class="text-[11px] text-slate-400 mt-0.5">
        {{ subtitle }}
      </p>
    </div>
    <button
      @click="$emit('close')"
      class="w-7 h-7 rounded-md flex items-center justify-center transition-colors cursor-pointer"
      style="color: #94a3b8;"
      @mouseenter="e => { e.currentTarget.style.background='#f1f5f9'; e.currentTarget.style.color='#475569'; }"
      @mouseleave="e => { e.currentTarget.style.background=''; e.currentTarget.style.color='#94a3b8'; }"
    >
      <X class="w-4 h-4" />
    </button>
  </div>
</template>

<script setup>
import { X } from '@lucide/vue';

defineProps({
  activeTabLabel: {
    type: String,
    required: true,
  },
  subtitle: {
    type: String,
    required: true,
  },
});

defineEmits(['close']);
</script>