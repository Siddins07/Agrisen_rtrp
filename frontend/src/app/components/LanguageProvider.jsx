import React, { createContext, useContext } from "react";
import { useTranslation } from "react-i18next";

const LanguageContext = createContext(undefined);

const createTranslationProxy = (i18n) =>
  new Proxy({}, {
    get: (_target, key) => {
      if (typeof key !== "string") {
        return undefined;
      }

      return i18n.t(key);
    }
  });

export const LanguageProvider = ({ children }) => {
  const { i18n } = useTranslation();
  const language = i18n.resolvedLanguage || i18n.language || "en";

  const changeLanguage = (lang) => {
    i18n.changeLanguage(lang);
    localStorage.setItem("lang", lang);
  };

  const value = {
    language,
    setLanguage: changeLanguage,
    changeLanguage,
    t: createTranslationProxy(i18n)
  };

  return <LanguageContext.Provider value={value}>{children}</LanguageContext.Provider>;
};

export const useLanguage = () => {
  const context = useContext(LanguageContext);
  if (!context) {
    throw new Error("useLanguage must be used within a LanguageProvider");
  }
  return context;
};