<template>
  <div 
    class="relative p-2.5 rounded-lg border border-l-4 text-left transition-all duration-150 shadow-xs hover:shadow-sm"
    :class="cardStyle"
  >
    
    <div class="absolute top-2 right-2 flex items-center gap-1.5">
      <span 
        v-if="showClass"
        class="text-[9px] font-extrabold px-1.5 py-0.5 rounded bg-white/90 text-slate-700 border border-slate-200/65 shadow-2xs"
      >
        {{ lesson.class }}
      </span>
      <span 
        v-if="isLab"
        class="text-[9px] font-bold px-1.5 py-0.5 rounded bg-emerald-100/90 text-emerald-800 border border-emerald-200/50"
      >
        LAB
      </span>
    </div>

    
    <h4 class="font-bold text-[13px] mt-0.5 leading-snug" :class="showClass ? 'pr-16' : 'pr-8'">
      {{ lesson.course }}
    </h4>
    
    
    <div class="mt-2 space-y-0.5">
      <div class="flex items-center gap-1 text-[11px]">
        <User class="w-3 h-3 shrink-0 opacity-60" />
        <span class="font-semibold truncate">{{ lesson.teacher }}</span>
      </div>
      <div class="flex items-center gap-1 text-[11px] opacity-75">
        <MapPin class="w-3 h-3 shrink-0 opacity-60" />
        <span class="truncate">{{ lesson.room }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { User, MapPin } from '@lucide/vue';

const props = defineProps({
  lesson: {
    type: Object,
    required: true
  },
  showClass: {
    type: Boolean,
    default: false
  }
});

const isLab = computed(() => {
  return props.lesson.room.toLowerCase().includes('lab');
});


const PALETTE = [
  'bg-blue-50/90   border-blue-200   border-l-blue-500   text-blue-900   hover:border-blue-300',
  'bg-purple-50/90 border-purple-200 border-l-purple-500 text-purple-900 hover:border-purple-300',
  'bg-emerald-50/90 border-emerald-200 border-l-emerald-500 text-emerald-900 hover:border-emerald-300',
  'bg-amber-50/90  border-amber-200  border-l-amber-500  text-amber-900  hover:border-amber-300',
  'bg-rose-50/90   border-rose-200   border-l-rose-500   text-rose-900   hover:border-rose-300',
  'bg-cyan-50/90   border-cyan-200   border-l-cyan-500   text-cyan-900   hover:border-cyan-300',
  'bg-violet-50/90 border-violet-200 border-l-violet-500 text-violet-900 hover:border-violet-300',
  'bg-teal-50/90   border-teal-200   border-l-teal-500   text-teal-900   hover:border-teal-300',
  'bg-orange-50/90 border-orange-200 border-l-orange-500 text-orange-900 hover:border-orange-300',
  'bg-indigo-50/90 border-indigo-200 border-l-indigo-500 text-indigo-900 hover:border-indigo-300',
];

function hashStr(str) {
  let h = 0;
  for (let i = 0; i < str.length; i++) h = (h * 31 + str.charCodeAt(i)) >>> 0;
  return h;
}

const cardStyle = computed(() => {
  const idx = hashStr(props.lesson.course) % PALETTE.length;
  return PALETTE[idx];
});
</script>