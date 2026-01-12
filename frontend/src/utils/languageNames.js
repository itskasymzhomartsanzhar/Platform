const LANGUAGE_CODE_TO_LOCALE = {
  RU: 'ru',
  EN: 'en',
  ES: 'es',
  FR: 'fr',
  DE: 'de',
  IT: 'it',
  PT: 'pt',
  TR: 'tr',
  UK: 'uk',
  UA: 'uk',
  PL: 'pl',
  JA: 'ja',
  JP: 'ja',
  ZH: 'zh',
  CN: 'zh',
  KR: 'ko',
  KO: 'ko',
  AR: 'ar',
  KZ: 'kk',
  UZ: 'uz'
};

const normalizeLanguageCode = (code) => {
  if (!code || typeof code !== 'string') {
    return '';
  }

  return code.trim().toUpperCase();
};

const toLocaleCode = (code) => {
  const normalized = normalizeLanguageCode(code);
  if (!normalized) {
    return '';
  }

  return LANGUAGE_CODE_TO_LOCALE[normalized] || normalized.toLowerCase();
};

export const getLanguageDisplayName = (languageCode, displayLocaleCode, fallback = '') => {
  const languageLocale = toLocaleCode(languageCode);
  if (!languageLocale) {
    return fallback || languageCode || '';
  }

  const displayLocale = toLocaleCode(displayLocaleCode) || 'en';

  if (typeof Intl === 'undefined' || typeof Intl.DisplayNames !== 'function') {
    return fallback || languageCode || '';
  }

  try {
    const displayNames = new Intl.DisplayNames([displayLocale], { type: 'language' });
    return displayNames.of(languageLocale) || fallback || languageCode || '';
  } catch (error) {
    return fallback || languageCode || '';
  }
};

export const getLanguageNativeName = (languageCode, fallback = '') =>
  getLanguageDisplayName(languageCode, languageCode, fallback);
