<template>
  <div class="min-h-screen text-slate-800 p-6 md:p-12 font-sans" style="background-color: #BBD5DA;">
    
  <header class="max-w-7xl mx-auto mb-8 bg-white border border-slate-200/80 p-6 rounded-2xl shadow-xs flex flex-col md:flex-row md:items-center md:justify-between gap-4 relative z-40">
    <div class="flex items-center gap-3">
      <div class="p-3 bg-indigo-50 rounded-xl border border-indigo-100">
        <CalendarRange class="w-6 h-6 text-indigo-600" />
      </div>
      <div>
        <h1 class="text-xl font-extrabold tracking-tight text-slate-900 leading-tight">
          Ders Programı Planlayıcı
        </h1>
      </div>
    </div>
  
  <div class="flex items-center flex-wrap gap-2">
    <button
      @click="isOpen = true"
      class="px-3.5 py-2.5 bg-white hover:bg-slate-50 border border-slate-200 text-slate-700 font-bold rounded-xl text-xs transition duration-150 cursor-pointer shadow-xs flex items-center gap-1.5"
      title="Ders programı verilerini düzenle"
    >
      <Settings class="w-3.5 h-3.5 text-slate-500" />
      <span>Veri Girişi</span>
    </button>

    
    <DataPanel
      v-model="isOpen"
      :form-data="formData"
      :initial-tab="dataPanelTab"
      @apply="applyChanges"
    />

    <button 
      @click="generateNewSchedule" 
      :disabled="loading"
      class="px-4 py-2.5 bg-indigo-600 hover:bg-indigo-700 disabled:bg-slate-200 disabled:text-slate-400 text-white font-semibold rounded-xl text-xs transition duration-150 active:scale-95 disabled:pointer-events-none flex items-center gap-1.5 shadow-xs cursor-pointer"
      title="Veritabanındaki kayıtlara göre ders programını yeniden hesapla"
    >
      <RefreshCw class="w-3.5 h-3.5" :class="{ 'animate-spin': loading }" />
      <span>{{ loading ? 'Hesaplanıyor...' : 'Yeniden Hesapla' }}</span>
    </button>


  </div>
  </header>

    <main class="max-w-7xl mx-auto">
      
      <div v-if="loading" class="flex flex-col items-center justify-center py-24 bg-white/90 border border-slate-200/80 rounded-2xl shadow-xs backdrop-blur-md">
        <div class="relative flex items-center justify-center">
          <div class="w-10 h-10 border-2 border-slate-200 border-t-indigo-600 rounded-full animate-spin"></div>
        </div>
        <p class="mt-4 text-slate-800 text-sm font-bold">Program hesaplanıyor, lütfen bekleyin...</p>
        <p class="mt-0.5 text-slate-500 text-xs">Ders dağılımı kontrol ediliyor.</p>
      </div>

      
      <div v-else-if="error && !solverFailure" class="bg-red-50 border border-red-200 text-red-950 p-6 rounded-2xl text-center shadow-xs">
        <AlertCircle class="w-10 h-10 text-red-500 mb-2 mx-auto" />
        <div class="font-bold text-sm">İşlem Başarısız</div>
        <p class="text-xs text-red-700 mt-1 max-w-sm mx-auto">{{ error }}</p>
        <div class="flex items-center justify-center gap-3 mt-4">
          <button @click="generateNewSchedule" class="px-4 py-2 bg-slate-900 hover:bg-slate-800 text-slate-200 border border-slate-800 text-xs font-semibold rounded-lg transition-colors cursor-pointer">
            Veritabanından Yükle
          </button>
        </div>
      </div>

      
      <div v-else-if="scheduleEntries.length === 0" class="flex flex-col items-center justify-center py-20 px-4 rounded-2xl border border-dashed border-slate-300 bg-white/80 shadow-xs text-center backdrop-blur-md">
        <div class="p-4 bg-indigo-50 rounded-2xl border border-indigo-100/80 mb-4 shadow-sm text-indigo-650">
          <Calendar class="w-10 h-10" />
        </div>
        <h2 class="text-base font-bold text-slate-900 mb-1">Ders Programı Hazır Değil</h2>
        <p class="text-slate-550 text-xs max-w-sm mb-5 leading-relaxed">
          Veri giriş panelinden ders, öğretmen, sınıf ve oda bilgilerini girerek veya veritabanındaki kayıtları kullanarak ders programını oluşturabilirsiniz.
        </p>
        <div class="flex items-center justify-center gap-3">
          <button 
            @click="generateNewSchedule"
            class="px-5 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white font-bold rounded-xl text-xs transition duration-150 cursor-pointer shadow-xs"
          >
            Veritabanından Üret
          </button>
        </div>
      </div>

      <div v-else>
        <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-5 pb-3">
          
          <div class="flex bg-slate-200/50 p-1 rounded-xl border border-slate-250/60 w-fit backdrop-blur-sm">
            <button 
              @click="activeViewMode = 'class'" 
              :class="activeViewMode === 'class' ? 'bg-indigo-600 text-white shadow-xs' : 'text-slate-600 hover:text-slate-900'"
              class="px-4 py-1.5 font-bold text-xs rounded-lg transition duration-150 cursor-pointer"
            >
              Sınıf Programı
            </button>
            <button 
              @click="activeViewMode = 'all_classes'" 
              :class="activeViewMode === 'all_classes' ? 'bg-indigo-600 text-white shadow-xs' : 'text-slate-600 hover:text-slate-900'"
              class="px-4 py-1.5 font-bold text-xs rounded-lg transition duration-150 cursor-pointer"
            >
              Tüm Sınıflar
            </button>
            <button 
              @click="activeViewMode = 'teacher'" 
              :class="activeViewMode === 'teacher' ? 'bg-indigo-600 text-white shadow-xs' : 'text-slate-600 hover:text-slate-900'"
              class="px-4 py-1.5 font-bold text-xs rounded-lg transition duration-150 cursor-pointer"
            >
              Öğretmen Programı
            </button>
          </div>
   
          <div class="flex items-center gap-3">
            <ClassSelector 
              v-if="activeViewMode === 'class'"
              v-model="selectedClass"
              :classes="availableClasses"
            />

            <TeacherSelector 
              v-if="activeViewMode === 'teacher'"
              v-model="selectedTeacher"
              :teachers="availableTeachers"
            />
          </div>
        </div>

        
        <ScheduleGrid 
          :schedule-entries="scheduleEntries"
          :mode="activeViewMode"
          :selected-class="selectedClass"
          :selected-teacher="selectedTeacher"
          :days="formData.working_days"
          :daily-hours="formData.daily_hours"
        />
      </div>
    </main>

    <!-- Başarı Bildirimi (Toast) -->
    <div 
      v-if="successMessage"
      class="fixed bottom-6 right-6 z-[999] bg-emerald-600 border border-emerald-500 text-white px-5 py-3 rounded-2xl shadow-xl flex items-center gap-2.5 transition-all duration-300 transform translate-y-0"
    >
      <CheckCircle class="w-5 h-5 text-emerald-100 shrink-0" />
      <span class="text-xs font-bold">{{ successMessage }}</span>
    </div>

  </div>
</template>

<script setup>
import { ref, computed } from 'vue';
import { CalendarRange, RefreshCw, AlertCircle, Calendar, Settings, CheckCircle } from '@lucide/vue';
import ClassSelector from './components/ClassSelector.vue';
import TeacherSelector from './components/TeacherSelector.vue';
import ScheduleGrid from './components/ScheduleGrid.vue';
import DataPanel from './components/DataPanel.vue';
import { generateSchedule, fetchDatabaseData } from './services/api';


const isOpen = ref(false);

const formData = ref({
  courses: [
    { name: "Matematik", is_lab_required: false },
    { name: "Fizik", is_lab_required: false },
    { name: "Kimya", is_lab_required: true },
    { name: "Programlama", is_lab_required: true },
    { name: "Tarih", is_lab_required: false }
  ],
  teachers: [
    { name: "Ahmet", skills: ["Matematik"], off_day: "Çarşamba" },
    { name: "Ayşe", skills: ["Fizik"], off_day: "Salı" },
    { name: "Mehmet", skills: ["Kimya"], off_day: "Perşembe" },
    { name: "Elif", skills: ["Programlama"], off_day: "Pazartesi" },
    { name: "Can", skills: ["Tarih"], off_day: "Cuma" },
    { name: "Fatma", skills: ["Tarih"], off_day: "Pazartesi" }
  ],
  classes: [
    { name: "Sınıf A", requirements: { "Matematik": 5, "Fizik": 5, "Kimya": 5, "Programlama": 5, "Tarih": 5 } },
    { name: "Sınıf B", requirements: { "Matematik": 5, "Fizik": 5, "Kimya": 5, "Programlama": 5, "Tarih": 5 } },
    { name: "Sınıf C", requirements: { "Matematik": 5, "Fizik": 5, "Kimya": 5, "Programlama": 5, "Tarih": 5 } }
  ],
  rooms: {
    lab_count: 4,
    class_count: 10
  },
  
  daily_hours: 5, 
  working_days: ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma"],
  
  constraints: {
    teacher_off_day: true,
    
    teacher_max_hours_check: false,
    teacher_class_check: false,
    prevent_course_piling: true,
    lunch_break_enabled: false, 
    max_daily_hours_enabled: true,
    max_daily_hours_limit: 5,
    
    max_consecutive_hours: 2,
    consecutive_hours_mode: 'soft',
    consecutive_hours_penalty: 10
  }
});


const scheduleEntries = ref([]);
const loading = ref(false);
const error = ref(null);
const successMessage = ref('');
const selectedClass = ref('Sınıf A');
const selectedTeacher = ref('');
const activeViewMode = ref('class');

// Çözücü başarısızlık durumu
const solverFailure = ref(false);
const suggestions = ref([]);
const failureReasons = ref({});

// DataPanel'de açılacak sekme
const dataPanelTab = ref('');

const showSuccess = (msg) => {
  successMessage.value = msg;
  setTimeout(() => {
    successMessage.value = '';
  }, 4000);
};

const availableClasses = computed(() => {
  const classes = scheduleEntries.value.map(e => e.class);
  return [...new Set(classes)].sort();
});

const availableTeachers = computed(() => {
  const teachers = scheduleEntries.value.map(e => e.teacher);
  return [...new Set(teachers)].sort();
});


const applyChanges = async () => {
  try {
    isOpen.value = false; 
    loading.value = true;
    error.value = null;
    solverFailure.value = false;
    suggestions.value = [];
    failureReasons.value = {};

    const data = await generateSchedule(formData.value);
    
    if (data.success) {
      scheduleEntries.value = data.schedule;
      updateSelectors();
      showSuccess("Ders programı başarıyla oluşturuldu ve optimize edildi!");
    } else if (data.failure) {
      
      solverFailure.value = true;
      suggestions.value = data.suggestions || [];
      failureReasons.value = data.failure_reasons || {};
      error.value = data.message;
    } else {
      throw new Error(data.message || 'Girilen veriler kısıtları ihlal ediyor, program üretilemedi.');
    }
  } catch (err) {
    
    const responseData = err.response?.data;
    if (responseData?.failure) {
      solverFailure.value = true;
      suggestions.value = responseData.suggestions || [];
      failureReasons.value = responseData.failure_reasons || {};
      error.value = responseData.message || 'Program üretilemedi.';
    } else {
      error.value = err.message || 'Program hesaplanırken bir hata oluştu.';
    }
    console.error(err);
  } finally {
    loading.value = false;
  }
};


const updateSelectors = () => {
  if (scheduleEntries.value.length > 0) {
    if (!availableClasses.value.includes(selectedClass.value)) {
      selectedClass.value = availableClasses.value[0];
    }
    if (!availableTeachers.value.includes(selectedTeacher.value)) {
      selectedTeacher.value = availableTeachers.value[0];
    }
  }
};

const generateNewSchedule = async () => {
  loading.value = true;
  error.value = null;
  solverFailure.value = false;
  suggestions.value = [];
  failureReasons.value = {};
  try {
    const data = await generateSchedule();
    if (data.success) {
      scheduleEntries.value = data.schedule;
      updateSelectors();
      showSuccess("Ders programı oluşturuldu!");
    } else if (data.failure) {
      solverFailure.value = true;
      suggestions.value = data.suggestions || [];
      failureReasons.value = data.failure_reasons || {};
      error.value = data.message;
    } else {
      throw new Error(data.message || 'Ders programı üretilemedi.');
    }
  } catch (err) {
    const responseData = err.response?.data;
    if (responseData?.failure) {
      solverFailure.value = true;
      suggestions.value = responseData.suggestions || [];
      failureReasons.value = responseData.failure_reasons || {};
      error.value = responseData.message || 'Program üretilemedi.';
    } else {
      error.value = err.message || 'Sunucuyla bağlantı kurulamadı veya ders programı oluşturulamadı.';
    }
    console.error(err);
  } finally {
    loading.value = false;
  }
};

const openPanelTab = (tab) => {
  dataPanelTab.value = tab;
  isOpen.value = true;
};
</script>