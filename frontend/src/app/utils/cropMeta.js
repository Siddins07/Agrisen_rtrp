export const getCropMeta = (crop) => {
  const key = String(crop || "").toLowerCase();

  const map = {
    rice: {
      icon: "🌾",
      color: "#EAB308",
      lightColor: "#FEF9C3",
      description: "Primary crop with high market demand and suitable for local conditions",
    },

    wheat: {
      icon: "🌾",
      color: "#EAB308",
      lightColor: "#FEF9C3",
      description: "Staple crop with stable yield and demand",
    },

    maize: {
      icon: "🌽",
      color: "#FACC15",
      lightColor: "#FEF9C3",
      description: "High yield crop with good market value",
    },

    chickpea: {
      icon: "🫘",
      color: "#4ADE80",
      lightColor: "#DCFCE7",
      description: "Improves soil fertility through nitrogen fixation",
    },

    moong: {
      icon: "🌱",
      color: "#86EFAC",
      lightColor: "#DCFCE7",
      description: "Boosts soil nutrients and supports next crop cycle",
    },

    pulses: {
      icon: "🫘",
      color: "#86EFAC",
      lightColor: "#DCFCE7",
      description: "Natural nitrogen fixation improves soil fertility",
    },

    mustard: {
      icon: "🌼",
      color: "#FACC15",
      lightColor: "#FEF9C3",
      description: "Oil crop with good market demand",
    },

    cotton: {
      icon: "☁️",
      color: "#D1D5DB",
      lightColor: "#F3F4F6",
      description: "Cash crop suitable for dry regions",
    },

    sugarcane: {
      icon: "🎋",
      color: "#4ADE80",
      lightColor: "#DCFCE7",
      description: "High revenue crop with long growth cycle",
    },

    watermelon: {
      icon: "🍉",
      color: "#4ADE80",
      lightColor: "#DCFCE7",
      description: "Short-term crop with quick returns",
    },

    default: {
      icon: "🌿",
      color: "#9CA3AF",
      lightColor: "#F3F4F6",
      description: "Suitable crop for rotation",
    },
  };

  const matchedKey = Object.keys(map).find(
    (name) => name !== "default" && key.includes(name)
  );

  return matchedKey ? map[matchedKey] : map.default;
};