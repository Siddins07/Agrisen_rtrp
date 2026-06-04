import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Droplets,
  RefreshCcw,
  MessageCircle,
  Leaf,
  Globe,
  IndianRupee,
  CalendarDays,
  TrendingUp,
  Beaker,
  ArrowRight,
  CloudSun,
  Sprout,
  FlaskConical,
  Sun,
  CloudRain,
  BarChart3 } from
"lucide-react";
import { useTranslation } from "../i18n/useTranslation";

const inputStyle =
"w-full p-4 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-emerald-500";

export default function AgriSenUI() {
  const { t } = useTranslation();
  const [step, setStep] = useState("language");
  const [chatOpen, setChatOpen] = useState(false);
  const [activeTab, setActiveTab] = useState("weather");
  const [selectedDay, setSelectedDay] = useState(null);
  const [confidence, setConfidence] = useState(0);

  useEffect(() => {
    if (step === "dashboard") {
      let start = 0;
      const interval = setInterval(() => {
        start += 1;
        if (start >= 87) clearInterval(interval);
        setConfidence(start);
      }, 15);
    }
  }, [step]);

  const tabs = [
  { id: "weather", icon: CloudSun, label: "Weather" },
  { id: "irrigation", icon: Droplets, label: "Irrigation" },
  { id: "rotation", icon: RefreshCcw, label: "Crop Rotation" },
  { id: "intercrop", icon: Leaf, label: "Intercropping" },
  { id: "fertilizer", icon: Beaker, label: "Fertilizers" },
  { id: "profit", icon: IndianRupee, label: "Estimated Profit" },
  { id: "calendar", icon: CalendarDays, label: "Seasonal Calendar" },
  { id: "market", icon: TrendingUp, label: "Market Price" },
  { id: "regional", icon: Globe, label: "Regional Trends" }];


  return (
    <div className="min-h-screen bg-gradient-to-br from-emerald-50 via-white to-emerald-100">
      <AnimatePresence mode="wait">

        {/* LANGUAGE PAGE */}
        {step === "language" &&
        <motion.div
          key="language"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="min-h-screen flex items-center justify-center">
          
            <div className="text-center">
              <h1 className="text-5xl font-bold text-emerald-700 mb-8">
                Welcome to AgriSen 🌾
              </h1>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-6">
                {["English", "Telugu", "Hindi", "Kannada", "Tamil", "Malayalam"].map((lang) =>
              <motion.button
                key={lang}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                onClick={() => setStep("input")}
                className="bg-white shadow-lg rounded-2xl py-6 px-10 text-lg">
                
                    {lang}
                  </motion.button>
              )}
              </div>
            </div>
          </motion.div>
        }

        {/* INPUT PAGE */}
        {step === "input" &&
        <motion.div
          key="input"
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -40 }}
          className="min-h-screen flex items-center justify-center px-6">
          
            <div className="w-full max-w-5xl bg-white shadow-2xl rounded-3xl p-10">
              <h2 className="text-3xl font-bold text-emerald-700 mb-6">
                Farm Details
              </h2>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <select className={inputStyle}>
                  <option>Soil Type</option>
                  <option>{t("soilAlluvial")}</option>
                  <option>Black Soil</option>
                  <option>Red Soil</option>
                  <option>Laterite Soil</option>
                  <option>Sandy Soil</option>
                  <option>Clay Soil</option>
                </select>

                <input placeholder="Previous Crop" className={inputStyle} />

                <select className={inputStyle}>
                  <option>Crop Season</option>
                  <option>Rabi</option>
                  <option>Kharif</option>
                  <option>Zaid</option>
                </select>

                <input placeholder="Land Size (Acres)" className={inputStyle} />

                <select className={inputStyle}>
                  <option>Select State</option>
                  <option>Andhra Pradesh</option>
                  <option>Telangana</option>
                  <option>Tamil Nadu</option>
                  <option>Karnataka</option>
                  <option>Kerala</option>
                </select>

                <input placeholder="District" className={inputStyle} />
              </div>

              <motion.button
              whileHover={{ scale: 1.03 }}
              whileTap={{ scale: 0.95 }}
              onClick={() => setStep("dashboard")}
              className="mt-10 w-full bg-emerald-600 text-white py-4 rounded-2xl flex justify-center items-center gap-2">
              
                Predict Crop <ArrowRight size={20} />
              </motion.button>
            </div>
          </motion.div>
        }

        {/* DASHBOARD */}
        {step === "dashboard" &&
        <motion.div
          key="dashboard"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="px-6 py-12">
          
            <div className="max-w-7xl mx-auto">

              {/* TOP GRID */}
              <div className="grid lg:grid-cols-2 gap-10 mb-12">

                {/* LEFT SIDE */}
                <div className="bg-white rounded-3xl shadow-2xl p-10 border">
                  <div className="flex items-center gap-3 mb-6">
                    <Sprout className="text-emerald-600" />
                    <h3 className="text-2xl font-bold text-emerald-700">
                      Recommended Crop
                    </h3>
                  </div>

                  <p className="text-4xl font-bold mb-2">Rice 🌾</p>
                  <p className="text-slate-500 mb-8">
                    Confidence: {confidence}%
                  </p>

                  <div className="space-y-6">
                    {[{ name: "Rice", value: 87 }, { name: "Wheat", value: 65 }, { name: "Maize", value: 52 }].map((crop) =>
                  <div key={crop.name}>
                        <div className="flex justify-between mb-2">
                          <span>{crop.name}</span>
                          <span>{crop.value}%</span>
                        </div>
                        <div className="w-full bg-slate-200 h-4 rounded-full overflow-hidden">
                          <motion.div
                        initial={{ width: 0 }}
                        animate={{ width: `${crop.value}%` }}
                        transition={{ duration: 1 }}
                        className="bg-emerald-600 h-4 rounded-full" />
                      
                        </div>
                      </div>
                  )}
                  </div>
                </div>

                {/* RIGHT SIDE */}
                <div className="bg-white rounded-3xl shadow-2xl p-10 border">
                  <div className="flex items-center gap-3 mb-6">
                    <BarChart3 className="text-emerald-600" />
                    <h3 className="text-2xl font-bold text-emerald-700">
                      {t("whyThisCrop")}
                    </h3>
                  </div>

                  <div className="space-y-6">
                    <AnimatedXai icon={FlaskConical} label={t("soilMatch")} text={t("xai.soilDescription")} />
                    <AnimatedXai icon={Sun} label={t("seasonalSuitability")} text={t("xai.seasonalDescription")} />
                    <AnimatedXai icon={CloudRain} label={t("rainfallMoisture")} text={t("xai.rainfallDescription")} />
                    <AnimatedXai icon={TrendingUp} label={t("marketDemand")} text={t("xai.marketDescription")} />
                  </div>
                </div>
              </div>

              {/* FEATURE TABS */}
              <div className="bg-white rounded-2xl shadow-lg p-4 flex gap-4 overflow-x-auto mb-8">
                {tabs.map((tab) => {
                const Icon = tab.icon;
                return (
                  <motion.button
                    key={tab.id}
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                    onClick={() => setActiveTab(tab.id)}
                    className={`flex flex-col items-center min-w-[110px] p-4 rounded-xl ${
                    activeTab === tab.id ? "bg-emerald-600 text-white" : "bg-slate-100"}`
                    }>
                    
                      <Icon />
                      <span className="text-xs mt-2">{tab.label}</span>
                    </motion.button>);

              })}
              </div>

              {/* WEATHER */}
              {activeTab === "weather" &&
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              className="bg-white rounded-3xl shadow-xl p-8">
              
                  <h3 className="text-xl font-semibold mb-6">
                    7-Day Weather Forecast
                  </h3>

                  <div className="grid grid-cols-2 md:grid-cols-7 gap-4">
                    {["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].map((day) =>
                <motion.div
                  key={day}
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                  onClick={() => setSelectedDay(day)}
                  className="p-4 bg-slate-100 rounded-xl text-center cursor-pointer">
                  
                        <p className="font-semibold">{day}</p>
                        <p>28°C</p>
                      </motion.div>
                )}
                  </div>

                  {selectedDay &&
              <div className="mt-8">
                      <h4 className="font-semibold mb-4">
                        Hourly Forecast – {selectedDay}
                      </h4>

                      <div className="grid grid-cols-2 md:grid-cols-6 gap-4">
                        {["6AM", "9AM", "12PM", "3PM", "6PM", "9PM"].map((time) =>
                  <motion.div
                    key={time}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="p-4 bg-slate-50 rounded-xl text-center shadow">
                    
                            <p className="text-sm">{time}</p>
                            <p className="font-semibold">27°C</p>
                          </motion.div>
                  )}
                      </div>
                    </div>
              }
                </motion.div>
            }
            </div>
          </motion.div>
        }
      </AnimatePresence>

      {/* CHATBOT */}
      <div className="fixed bottom-6 right-6 z-50">
        <AnimatePresence>
          {chatOpen &&
          <motion.div
            initial={{ opacity: 0, y: 40 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 40 }}
            className="mb-4 w-80 h-96 bg-white rounded-2xl shadow-2xl p-4">
            
              <p className="font-semibold mb-2">AgriSen Assistant</p>
            </motion.div>
          }
        </AnimatePresence>

        <motion.button
          whileHover={{ scale: 1.1 }}
          whileTap={{ scale: 0.9 }}
          onClick={() => setChatOpen(!chatOpen)}
          className="bg-emerald-600 text-white p-4 rounded-full shadow-xl">
          
          <MessageCircle />
        </motion.button>
      </div>
    </div>);

}

function AnimatedXai({
  icon: Icon,
  label,
  text




}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className="bg-emerald-50 rounded-xl p-5 border border-emerald-100 flex gap-3">
      
      <Icon className="text-emerald-600 mt-1" size={18} />
      <div>
        <p className="font-semibold text-emerald-700 mb-1">{label}</p>
        <p className="text-sm text-slate-600 leading-relaxed">{text}</p>
      </div>
    </motion.div>);

}