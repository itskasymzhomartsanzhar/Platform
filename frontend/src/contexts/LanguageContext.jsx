
import React, { createContext, useContext, useState, useEffect } from 'react';
import API from '../utils/api';

const LanguageContext = createContext();

export const useLanguage = () => {
  const context = useContext(LanguageContext);
  if (!context) {
    throw new Error('useLanguage must be used within LanguageProvider');
  }
  return context;
};

export const LanguageProvider = ({ children }) => {
  const [currentLanguage, setCurrentLanguage] = useState(null);
  const [translations, setTranslations] = useState({});
  const [loading, setLoading] = useState(true);

  // Загрузка языка пользователя при монтировании
  useEffect(() => {
    loadUserLanguage();
  }, []);

  const loadUserLanguage = async () => {
    try {
      const response = await API.get('me/');

      // Проверяем, есть ли language_code в ответе
      const languageCode = response.data.language_code;
      const languageName = response.data.language_name;
      const languageId = response.data.language;

      if (languageCode) {
        console.log('Загружен язык пользователя:', languageCode, languageName);
        const userLanguage = {
          id: languageId,
          language_code: languageCode,
          language: languageName,
          language_ru_version: languageName
        };
        setCurrentLanguage(userLanguage);
        await loadTranslations(languageCode);
      } else {
        // Язык по умолчанию - Русский
        console.log('Язык не найден, устанавливаем русский по умолчанию');
        const defaultLang = {
          id: null,
          language_code: 'RU',
          language: 'Русский',
          language_ru_version: 'Русский'
        };
        setCurrentLanguage(defaultLang);
        await loadTranslations('RU');
      }
    } catch (error) {
      console.error('Ошибка загрузки языка:', error);
      const defaultLang = {
        id: null,
        language_code: 'RU',
        language: 'Русский',
        language_ru_version: 'Русский'
      };
      setCurrentLanguage(defaultLang);
      await loadTranslations('RU');
    } finally {
      setLoading(false);
    }
  };

  const loadTranslations = async (languageCode) => {
    // Проверяем, что languageCode валидный
    if (!languageCode || typeof languageCode !== 'string') {
      console.error('Неверный код языка:', languageCode);
      languageCode = 'EN'; // Используем английский по умолчанию
    }

    try {
      console.log('Загрузка переводов для языка:', languageCode);
      // Динамический импорт переводов
      const translationModule = await import(`../translations/${languageCode}.js`);
      setTranslations(translationModule.default);
      console.log('Переводы успешно загружены для', languageCode);
    } catch (error) {
      console.warn(`Файл переводов для ${languageCode} не найден, используем английский`);
      // Если файл для языка не найден, загружаем английский
      try {
        const translationModule = await import('../translations/EN.js');
        setTranslations(translationModule.default);
        console.log('Загружены переводы EN (fallback)');
      } catch (fallbackError) {
        console.error('Критическая ошибка: не удалось загрузить переводы EN:', fallbackError);
        // В крайнем случае загружаем русский
        try {
          const ruModule = await import('../translations/RU.js');
          setTranslations(ruModule.default);
          console.log('Загружены переводы RU (last fallback)');
        } catch (lastError) {
          console.error('Критическая ошибка загрузки переводов:', lastError);
        }
      }
    }
  };

  // ✅ ПРАВИЛЬНАЯ функция смены языка
  const changeLanguage = async (language) => {
    try {
      // Используем новый эндпоинт change-language с language_code
      await API.patch('change-language/', {
        language_code: language.language_code
      });

      setCurrentLanguage(language);
      await loadTranslations(language.language_code);
      
      return true;
    } catch (error) {
      console.error('Ошибка смены языка:', error);
      throw error;
    }
  };

  // Функция для получения перевода
  const t = (key, params = {}) => {
    const keys = key.split('.');
    let translation = translations;

    for (const k of keys) {
      if (translation && translation[k]) {
        translation = translation[k];
      } else {
        console.warn(`Перевод не найден для ключа: ${key}`);
        return key; // Возвращаем ключ, если перевод не найден
      }
    }

    // Замена параметров в строке
    if (typeof translation === 'string') {
      return translation.replace(/\{\{(\w+)\}\}/g, (match, param) => {
        return params[param] !== undefined ? params[param] : match;
      });
    }

    return translation;
  };

  const value = {
    currentLanguage,
    translations,
    loading,
    changeLanguage,
    t
  };

  return (
    <LanguageContext.Provider value={value}>
      {loading ? (
        <div style={{ 
          display: 'flex', 
          justifyContent: 'center', 
          alignItems: 'center', 
          height: '100vh' 
        }}>
          Загрузка...
        </div>
      ) : (
        children
      )}
    </LanguageContext.Provider>
  );
};
