<template>
  <div class="flex items-center gap-2 bg-white border border-slate-200 px-3.5 py-1.5 rounded-lg shadow-sm">
    <span class="text-xs font-semibold text-slate-500 uppercase tracking-wider">Sınıf:</span>
    <select 
      :value="modelValue"
      @change="$emit('update:modelValue', $event.target.value)"
      class="bg-transparent text-slate-800 text-xs font-bold focus:outline-none cursor-pointer pr-2"
    >
      <option v-for="cls in classes" :key="cls" :value="cls" class="bg-white text-slate-800">
        {{ cls }}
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
  classes: {
    type: Array,
    required: true
  }
});

defineEmits(['update:modelValue']);
</script>
