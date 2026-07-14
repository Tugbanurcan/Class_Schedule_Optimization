import axios from 'axios';

const API_BASE_URL = 'http://127.0.0.1:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Sunucuya ders programı üretmesi için istek gönderir
 * @param {Object|null} jsonData 
 * @returns {Promise<Object>} Sunucudan dönen yanıt nesnesi 
 */
export async function generateSchedule(jsonData = null) {
  try {
    const response = await api.post('/generate-schedule/', jsonData || {});
    return response.data;
  } catch (error) {
    const errMsg = error?.response?.data?.message || 'Sunucuyla bağlantı hatası oluştu veya sunucu isteği işleyemedi.';
    throw new Error(errMsg);
  }
}

/**
 * Veritabanındaki mevcut kayıtları JSON formatında getirir.
 * @returns {Promise<Object>} Sunucudan dönen veri nesnesi 
 */
export async function fetchDatabaseData() {
  try {
    const response = await api.get('/data/');
    return response.data;
  } catch (error) {
    const errMsg = error?.response?.data?.message || 'Veritabanı verileri indirilemedi.';
    throw new Error(errMsg);
  }
}
