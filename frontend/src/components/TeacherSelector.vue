<template>
  <div class="flex items-center gap-2 bg-white border border-slate-200 px-3.5 py-1.5 rounded-lg shadow-sm">
    <span class="text-xs font-semibold text-slate-500 uppercase tracking-wider">Öğretmen:</span>
    <select 
      :value="modelValue"
      @change="$emit('update:modelValue', $event.target.value)"
      class="bg-transparent text-slate-800 text-xs font-bold focus:outline-none cursor-pointer pr-2"
    >
      <option v-for="t in teachers" :key="t" :value="t" class="bg-white text-slate-800">
        {{ t }}
      </option>
    </select>
  </div>
</template>

<script setup>
defineProps({
  modelValue: {
    type: String,
    required: true
  },
  teachers: {
    type: Array,
    required: true
  }
});

defineEmits(['update:modelValue']);
</script>
