export const loadTranslationsForLanguage = async (languageCode) => {
  const normalized = languageCode ? String(languageCode).toUpperCase() : 'EN';
  try {
    const module = await import(`../translations/${normalized}.js`);
    return module.default || {};
  } catch (error) {
    const fallback = await import('../translations/EN.js');
    return fallback.default || {};
  }
};

export const translateKey = (translations, key, params = {}) => {
  if (!translations || !key) {
    return key;
  }

  const keys = key.split('.');
  let value = translations;

  for (const part of keys) {
    if (value && value[part] !== undefined) {
      value = value[part];
    } else {
      return key;
    }
  }

  if (typeof value === 'string') {
    return value.replace(/\{\{(\w+)\}\}/g, (match, param) =>
      params[param] !== undefined ? params[param] : match
    );
  }

  return value;
};
