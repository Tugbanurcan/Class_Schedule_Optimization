<template>
  <div class="space-y-6 max-w-xl pb-10">
    <div class="bg-white border border-slate-200 rounded-xl p-5 shadow-xs">
      <h4 class="text-[13px] font-bold text-slate-800 mb-4 flex items-center gap-2">
        <span class="w-2 h-2 rounded-full bg-indigo-500"></span>
        Okul Zaman Planı
      </h4>
      <div class="space-y-4">
        <div>
          <label class="text-[11px] font-bold text-slate-400 uppercase tracking-wider block mb-1.5">Günlük Ders Saati</label>
          <input
            v-model.number="formData.daily_hours"
            type="number" min="1" max="15"
            class="w-full border border-slate-200 rounded-lg px-3 py-2 text-[12px] text-slate-700 outline-none bg-slate-50 focus:border-teal-500 transition-colors font-semibold"
          />
          <span class="text-[9px] text-slate-400 mt-1 block">Bir günde toplam kaç saat ders işleneceğini seçin.</span>
        </div>

        <div>
          <label class="text-[11px] font-bold text-slate-400 uppercase tracking-wider block mb-2">Çalışma Günleri</label>
          <div class="flex flex-wrap gap-2">
            <button
              v-for="d in workingDaysOptions"
              :key="d"
              type="button"
              @click="toggleWorkingDay(d)"
              class="px-2.5 py-1.5 rounded-lg text-[11px] font-bold border transition-all cursor-pointer"
              :class="formData.working_days.includes(d) 
                ? 'bg-teal-500 border-teal-500 text-white' 
                : 'bg-slate-50 border-slate-200 text-slate-600'"
            >
              {{ d }}
            </button>
          </div>
        </div>
      </div>
    </div>

    <div class="bg-white border border-slate-200 rounded-xl p-5 shadow-xs">
      <h4 class="text-[13px] font-bold text-slate-800 mb-4 flex items-center gap-2">
        <span class="w-2 h-2 rounded-full bg-rose-500 animate-pulse"></span>
        Katı Kısıtlamalar (Hard Constraints)
      </h4>
      <div class="space-y-4">
        <div class="flex items-center justify-between">
          <div>
            <label class="text-[12px] font-semibold text-slate-700">Öğretmen İzin Günleri</label>
            <p class="text-[10px] text-slate-400 leading-normal">Öğretmenler izin günlerinde derse atanamazlar.</p>
          </div>
          <button
            type="button"
            @click="formData.constraints.teacher_off_day = !formData.constraints.teacher_off_day"
            class="relative w-9 h-5 rounded-full transition-all duration-200 shrink-0 cursor-pointer"
            :style="formData.constraints.teacher_off_day ? 'background:#14b8a6;' : 'background:#cbd5e1;'"
          >
            <span
              class="absolute top-0.5 w-4 h-4 bg-white rounded-full shadow transition-transform duration-200"
              :style="formData.constraints.teacher_off_day ? 'transform:translateX(16px)' : 'transform:translateX(2px)'"
            />
          </button>
        </div>

        <div class="flex items-center justify-between border-t border-slate-100 pt-3">
          <div>
            <label class="text-[12px] font-semibold text-slate-700">Öğle Arası (4. Saat Boş)</label>
            <p class="text-[10px] text-slate-400 leading-normal">Günün 4. ders saati hiçbir sınıfa ders atanmaz (öğle yemeği molası).</p>
          </div>
          <button
            type="button"
            @click="formData.constraints.lunch_break_enabled = !formData.constraints.lunch_break_enabled"
            class="relative w-9 h-5 rounded-full transition-all duration-200 shrink-0 cursor-pointer"
            :style="formData.constraints.lunch_break_enabled ? 'background:#14b8a6;' : 'background:#cbd5e1;'"
          >
            <span
              class="absolute top-0.5 w-4 h-4 bg-white rounded-full shadow transition-transform duration-200"
              :style="formData.constraints.lunch_break_enabled ? 'transform:translateX(16px)' : 'transform:translateX(2px)'"
            />
          </button>
        </div>
      </div>
    </div>

    <div class="bg-white border border-slate-200 rounded-xl p-5 shadow-xs">
      <h4 class="text-[13px] font-bold text-slate-800 mb-4 flex items-center gap-2">
        <span class="w-2 h-2 rounded-full bg-amber-500"></span>
        Ardışık Ders Sınırı
      </h4>
      <div class="space-y-4">
        <div>
          <label class="text-[11px] font-bold text-slate-400 uppercase tracking-wider block mb-1.5">Kısıt Modu</label>
          <select
            v-model="formData.constraints.consecutive_hours_mode"
            class="w-full border border-slate-200 rounded-lg px-3 py-2 text-[12px] text-slate-700 outline-none bg-slate-50 focus:border-teal-500 transition-colors cursor-pointer"
          >
            <option value="disabled">Devre Dışı</option>
            <option value="soft">Esnek Kısıt (Soft Constraint - Ceza Puanlı)</option>
            <option value="hard">Katı Kısıt (Hard Constraint - Kesin Sınır)</option>
          </select>
        </div>

        <div v-if="formData.constraints.consecutive_hours_mode !== 'disabled'" class="grid grid-cols-2 gap-4 pt-3 border-t border-slate-100">
          <div>
            <label class="text-[11px] font-bold text-slate-400 uppercase tracking-wider block mb-1.5">Maks. Ardışık Saat</label>
            <input
              v-model.number="formData.constraints.max_consecutive_hours"
              type="number" min="1" max="8"
              class="w-full border border-slate-200 rounded-lg px-3 py-1.5 text-[12px] text-slate-700 outline-none bg-slate-50 focus:border-teal-500 transition-colors font-semibold"
            />
            <span class="text-[9px] text-slate-400 mt-1 block">Aynı ders arka arkaya en fazla kaç saat gelsin?</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
const props = defineProps({
  formData: {
    type: Object,
    required: true,
  },
});

const workingDaysOptions = ['Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma', 'Cumartesi'];

const toggleWorkingDay = (day) => {
  const index = props.formData.working_days.indexOf(day);
  if (index > -1) {
    props.formData.working_days.splice(index, 1);
  } else {
    props.formData.working_days.push(day);
  }
};
</script>