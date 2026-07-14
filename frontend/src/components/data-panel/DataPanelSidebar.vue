<template>
  <div class="w-52 shrink-0 flex flex-col" style="background: #0f172a;">
    <div class="px-4 pt-5 pb-4">
      <div class="flex items-center gap-2.5 mb-1">
        <div class="w-7 h-7 rounded-lg flex items-center justify-center shrink-0" style="background: rgba(20,184,166,0.15);">
          <LayoutGrid class="w-3.5 h-3.5" style="color: #2dd4bf;" />
        </div>
        <span class="text-sm font-bold text-white leading-tight">Veri Girişi</span>
      </div>
    </div>

    <nav class="flex-1 px-2 space-y-0.5">
      <button
        v-for="tab in tabs"
        :key="tab.id"
        @click="$emit('change-tab', tab.id)"
        class="w-full flex items-center gap-2.5 px-3 py-2.5 rounded-lg text-[13px] font-medium transition-all text-left cursor-pointer"
        :style="activeTab === tab.id
          ? 'background: rgba(20,184,166,0.12); color: #2dd4bf; border-left: 2px solid #14b8a6;'
          : 'color: #64748b; border-left: 2px solid transparent;'"
        @mouseenter="e => { if(activeTab !== tab.id) { e.currentTarget.style.color='#94a3b8'; e.currentTarget.style.background='rgba(255,255,255,0.04)'; } }"
        @mouseleave="e => { if(activeTab !== tab.id) { e.currentTarget.style.color='#64748b'; e.currentTarget.style.background=''; } }"
      >
        <component :is="tab.icon" class="w-3.5 h-3.5 shrink-0" />
        <span class="flex-1">{{ tab.label }}</span>
        <span
          class="text-[10px] px-1.5 py-0.5 rounded-md font-bold tabular-nums"
          :style="activeTab === tab.id
            ? 'background: rgba(20,184,166,0.2); color: #2dd4bf;'
            : 'background: rgba(255,255,255,0.06); color: #475569;'"
        >{{ tabCounts[tab.id] || 0 }}</span>
      </button>
    </nav>

    <div class="p-3" style="border-top: 1px solid rgba(255,255,255,0.06);">
      <div v-if="validationErrors.length > 0" class="mb-3 max-h-32 overflow-y-auto space-y-1.5 px-2 py-2 bg-red-50/80 border border-red-200 rounded-lg">
        <div v-for="(err, i) in validationErrors" :key="i" class="flex items-start gap-1.5">
          <AlertTriangle class="w-3.5 h-3.5 shrink-0 mt-0.5 text-red-500" />
          <p class="text-[10px] leading-tight text-red-600 font-semibold">{{ err }}</p>
        </div>
      </div>
      <button
        @click="$emit('apply')"
        :disabled="validationErrors.length > 0"
        class="w-full py-2.5 rounded-lg text-[13px] font-bold flex items-center justify-center gap-1.5 transition-all"
        :style="validationErrors.length > 0
          ? 'background: #1e293b; color: #475569; cursor: not-allowed;'
          : 'background: linear-gradient(135deg, #0d9488, #0891b2); color: white; cursor: pointer; box-shadow: 0 4px 12px rgba(13,148,136,0.35);'"
        @mouseenter="e => { if(validationErrors.length === 0) e.currentTarget.style.opacity='0.9' }"
        @mouseleave="e => e.currentTarget.style.opacity='1'"
      >
        Ders Programını Oluştur
      </button>
    </div>
  </div>
</template>

<script setup>
import { AlertTriangle, LayoutGrid } from '@lucide/vue';

defineProps({
  tabs: {
    type: Array,
    required: true,
  },
  activeTab: {
    type: String,
    required: true,
  },
  validationErrors: {
    type: Array,
    required: true,
  },
  tabCounts: {
    type: Object,
    required: true,
  },
});

defineEmits(['change-tab', 'apply']);
</script>