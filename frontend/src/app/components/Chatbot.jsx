import { useEffect, useRef, useState } from "react";
import { motion, AnimatePresence } from "motion/react";
import { MessageCircle, ArrowRight } from "lucide-react";
import { useTranslation } from "../../i18n/useTranslation";
import { getChatResponse } from "../../services/apiService";

export function Chatbot({
  weather = {},
  prediction = {},
  forecast = {},
  crop = "",
  state = "",
  district = "",
  marketData = {},
  irrigation = {},
  fertilizer = {},
}) {
  const { t, language } = useTranslation();
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState([
    { role: "bot", text: t("chat_greeting") },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);
  const currentLang = language || "en";
  const quickPrompts = [
    t("low_rainfall_crops"),
    t("irrigation_advice"),
    t("fertilizer_for_rice"),
    t("market_price_trends"),
    t("crop_rotation_ideas"),
  ];

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const sendMessage = async (presetMessage) => {
    const message = (presetMessage ?? input).trim();
    if (!message || loading) return;

    console.log("CHAT REQUEST:", message);
    setMessages((prev) => [...prev, { role: "user", text: message }]);
    setInput("");
    setLoading(true);

    try {
      const response = await getChatResponse({
        message,
        weather,
        prediction,
        forecast,
        crop,
        state,
        district,
        market_data: marketData,
        irrigation_data: irrigation,
        fertilizer_data: fertilizer,
        language: currentLang,
      });
      console.log("CHAT RESPONSE:", response);
      setMessages((prev) => [...prev, { role: "bot", text: response?.message || response?.response || t("chat_error") }]);
    } catch (error) {
      console.log("CHAT RESPONSE:", error);
      setMessages((prev) => [...prev, { role: "bot", text: t("chat_error") }]);
    } finally {
      setLoading(false);
    }
  };

  const showQuickPrompts = true;

  return (
    <div className="fixed bottom-6 right-6 z-50">
      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ opacity: 0, y: 24, scale: 0.96 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 24, scale: 0.96 }}
            transition={{ duration: 0.2 }}
            className="mb-4 w-80 md:w-96 h-[500px] bg-white rounded-3xl shadow-2xl border border-slate-100 overflow-hidden flex flex-col"
          >
            <div className="bg-gradient-to-r from-emerald-600 to-emerald-700 text-white p-4">
              <p className="font-semibold text-lg">{t("chat_assistant_title")}</p>
              <p className="text-sm text-emerald-100">{t("chat_assistant_subtitle")}</p>
            </div>

            <div className="flex-1 overflow-y-auto p-4 space-y-3">
              {messages.map((msg, index) => (
                <div key={`${msg.role}-${index}`} className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
                  <div
                    className={`max-w-[85%] p-3 rounded-2xl text-sm leading-relaxed ${msg.role === "user"
                      ? "bg-gradient-to-br from-emerald-600 to-emerald-700 text-white"
                      : "bg-slate-100 text-slate-800"}`}
                  >
                    {msg.text}
                  </div>
                </div>
              ))}

              {loading && (
                <div className="flex justify-start">
                  <div className="bg-slate-100 p-3 rounded-2xl text-sm text-slate-500">{t("thinking")}</div>
                </div>
              )}

              <div ref={messagesEndRef} />
            </div>

            <div className="p-4 border-t border-slate-100">
              {showQuickPrompts && (
                <div className="mb-3 max-h-24 overflow-y-auto">
                  <div className="flex gap-2 overflow-x-auto whitespace-nowrap py-2 scroll-smooth">
                    {quickPrompts.map((prompt) => (
                      <button
                        key={prompt}
                        type="button"
                        onClick={() => sendMessage(prompt)}
                        disabled={loading}
                        className="flex-shrink-0 bg-green-100 text-green-700 px-4 py-2 rounded-full text-sm hover:bg-green-200 transition-all duration-200 cursor-pointer disabled:opacity-60"
                      >
                        {prompt}
                      </button>
                    ))}
                  </div>
                </div>
              )}

              <div className="flex gap-2">
                <input
                  type="text"
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && sendMessage()}
                  placeholder={t("chat_placeholder")}
                  className="flex-1 p-3 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-emerald-500 text-sm"
                />
                <button
                  onClick={sendMessage}
                  disabled={loading}
                  className="bg-gradient-to-br from-emerald-600 to-emerald-700 text-white p-3 rounded-xl hover:from-emerald-700 hover:to-emerald-800 transition-all disabled:opacity-60"
                >
                  <ArrowRight className="w-5 h-5" />
                </button>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      <motion.button
        whileHover={{ scale: 1.08 }}
        whileTap={{ scale: 0.92 }}
        onClick={() => setOpen((prev) => !prev)}
        className="bg-gradient-to-br from-emerald-600 to-emerald-700 hover:from-emerald-700 hover:to-emerald-800 text-white p-4 rounded-full shadow-2xl transition-all"
      >
        <MessageCircle className="w-6 h-6" />
      </motion.button>
    </div>
  );
}
