import axios from 'axios';

const api = axios.create({
  baseURL: (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000') + '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 20000,
});

export const predictCrop = async (data) => {
  try {
    console.log("API CALL →", "/prediction/predict", data);
    const response = await api.post('/prediction/predict', data);
    console.log("API RAW RESPONSE:", response);
    console.log("API DATA:", response.data);
    return response.data;
  } catch (error) {
    console.error('API Error (predictCrop):', error);
    return {
      predicted_crop: "Unable to retrieve data",
      confidence_score: 0.0,
      alternative_crops: [],
      is_mock: true
    };
  }
};

export const getChatResponse = async (data) => {
  try {
    console.log("API CALL →", "/chat/chat", data);
    const response = await api.post('/chat/chat', data);
    return response.data;
  } catch (error) {
    console.error('API Error (Chat):', error);
    return {
      response: "I'm having trouble retrieving data at the moment. Please try again.",
      message: "I'm having trouble retrieving data at the moment. Please try again.",
      weather: {},
      prediction: {},
    };
  }
};

export const getWeather = async (lat, lon) => {
  try {
    const url = `/weather?lat=${lat}&lon=${lon}`;
    console.log("API CALL →", url);
    const response = await api.get(url);
    return response.data;
  } catch (error) {
    console.error('API Error (Weather):', error);
    return {
      temperature: 27,
      humidity: 60,
      conditions: "Weather service unavailable",
      wind_speed: 3,
      rainfall_probability: 20,
      fallback: true,
    };
  }
};

export const getForecast = async (lat, lon) => {
  try {
    const res = await api.get(`/weather/forecast?lat=${lat}&lon=${lon}`);
    return res.data;
  } catch (e) {
    console.error("Forecast error:", e);
    return { list: [] };
  }
};

export const getMarketPrices = async ({ state, district, commodity, land_size }) => {
  try {
    console.log("API CALL →", "/market-price", { state, district, commodity, land_size });
    const response = await api.post('/market-price', {
      state,
      district,
      commodity,
      land_size,
    });
    console.log("API RAW RESPONSE:", response);
    console.log("API DATA:", response.data);
    return response.data;
  } catch (error) {
    console.error('API Error (Market):', error);
    return {
      success: false,
      error: 'No market data available for this crop',
      markets: [],
    };
  }
};

export const getGeoLocation = async (lat, lon, type = "agriculture") => {
  try {
    const url = `/geo/nearby?lat=${lat}&lon=${lon}&type=${type}`;
    console.log("API CALL →", url);
    const response = await api.get(url);
    return response.data;
  } catch (error) {
    console.error('API Error (GeoLocation):', error);
    return { places: [] };
  }
};

export default api;
