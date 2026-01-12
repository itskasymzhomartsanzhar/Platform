import React, { useState, useEffect, useMemo, useRef } from "react";
import "./Login.scss";
import { 
  Crown,
  Sun,
  Moon,
  Globe,
  Check
 } from "lucide-react";
import { Link, useNavigate } from "react-router-dom";
import API from "../../utils/api";
import RegisterData from "../RegisterData/RegisterData";
import { getLanguageDisplayName, getLanguageNativeName } from "../../utils/languageNames";
import { loadTranslationsForLanguage, translateKey } from "../../utils/translationLoader";
import { FLAGS } from "../Navbar/flagConstants.jsx";

const Login = ({ setAuth }) => {
  const [active, setActive] = useState("login");
  const [step, setStep] = useState("credentials"); // credentials → data
  const [username, setUsername] = useState("sanzhar.kasymzhomart@gmail.com");
  const [password, setPassword] = useState("qwerty123");
  const [tgCode, setTgCode] = useState("57623");
  const [tgLink, setTgLink] = useState(null);
  const [error, setError] = useState("");
  const [darkMode, setDarkMode] = useState(true);
  const [languages, setLanguages] = useState([]);
  const [selectedLanguage, setSelectedLanguage] = useState(null);
  const [isLangOpen, setIsLangOpen] = useState(false);
  const [uiTranslations, setUiTranslations] = useState({});
  const [restoreEmail, setRestoreEmail] = useState("");
  const [restoreMessage, setRestoreMessage] = useState("");
  const [restoreError, setRestoreError] = useState("");
  const [sendingReset, setSendingReset] = useState(false);
  const langRef = useRef(null);
  const navigate = useNavigate();

  useEffect(() => {
    if (darkMode) {
      document.body.classList.add("dark");
    } else {
      document.body.classList.remove("dark");
    }
  }, [darkMode]);

  // Загружаем список языков при монтировании компонента
  useEffect(() => {
    (async () => {
      try {
        const res = await API.get("language/");
        setLanguages(res.data);
        // Устанавливаем русский язык по умолчанию
        const defaultLang = res.data.find(lang => lang.language_code === "RU");
        if (defaultLang) {
          setSelectedLanguage(defaultLang);
        } else if (res.data.length > 0) {
          setSelectedLanguage(res.data[0]);
        }
      } catch (err) {
        console.error("Ошибка загрузки языков:", err);
      }
    })();
  }, []);

  const handleNotify = async () => {
    addNotification(`Переход к курсу`, 'error', 5000);
  };

  useEffect(() => {
    (async () => {
      try {
        const res = await API.post("create_start_tg_link/");
        setTgLink(res.data.link);
      } catch {
        setError("Ошибка при генерации кода");
      }
    })();
  }, [active]);

  useEffect(() => {
    setError("");
    setRestoreError("");
    setRestoreMessage("");
  }, [active, step]);

  useEffect(() => {
    (async () => {
      const languageCode = selectedLanguage?.language_code || 'EN';
      const translations = await loadTranslationsForLanguage(languageCode);
      setUiTranslations(translations);
    })();
  }, [selectedLanguage?.language_code]);

  useEffect(() => {
    const handleClickOutside = (event) => {
      if (langRef.current && !langRef.current.contains(event.target)) {
        setIsLangOpen(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const t = useMemo(
    () => (key, params = {}) => translateKey(uiTranslations, key, params),
    [uiTranslations]
  );

  const validateInputs = ({ username, password, tgCode, checkCode = false }) => {
    const emailRegex = /^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$/i;

    if (!emailRegex.test(username)) {
      return "Введите корректный email";
    }
    if (password.length < 8) {
      return "Пароль должен быть не меньше 8 символов";
    }
    if (checkCode && !tgCode) {
      return "Введите код из Telegram";
    }
    return null;
  };

  const handleLogin = async (e) => {
    e.preventDefault();
    setError("");

    const validationError = validateInputs({ username, password });
    if (validationError) {
      setError(validationError);
      return;
    }

    try {
      const res = await API.post("login/", { email: username, password });
      localStorage.setItem("access", res.data.access);
      localStorage.setItem("refresh", res.data.refresh);
      setAuth(true);
      navigate("/");
    } catch {
      setError("Неверный логин или пароль");
    }
  };

  const handleTelegramLogin = async (e) => {
    e.preventDefault();
    setError("");

    // Проверка кода (должен быть 6 цифр)
    if (!tgCode || tgCode.length !== 6) {
      setError("Введите 6-значный код из Telegram");
      return;
    }

    try {
      const res = await API.post("telegram/login-with-code/", { code: tgCode });

      if (res.data.success && res.data.tokens) {
        localStorage.setItem("access", res.data.tokens.access);
        localStorage.setItem("refresh", res.data.tokens.refresh);
        setAuth(true);
        navigate("/");
      } else {
        setError("Ошибка входа");
      }
    } catch (err) {
      const errorMessage = err.response?.data?.error || "Неверный или истёкший код";
      setError(errorMessage);
    }
  };

  const handleInitialSignup = (e) => {
    e.preventDefault();
    setError("");

    const validationError = validateInputs({ username, password, tgCode, checkCode: true });
    if (validationError) {
      setError(validationError);
      return;
    }

    setStep("data");
  };

  const handleSendResetLink = async (e) => {
    e.preventDefault();
    setRestoreError("");
    setRestoreMessage("");

    if (!restoreEmail) {
      setRestoreError(t("auth.enterEmail"));
      return;
    }

    try {
      setSendingReset(true);
      await API.post("password-reset/", { email: restoreEmail });
      setRestoreMessage(t("auth.resetLinkSent"));
    } catch (err) {
      setRestoreError(t("auth.resetRequestError"));
    } finally {
      setSendingReset(false);
    }
  };

  const handleFinalSignup = async (formData) => {
    setError("");
    try {
      const payload = {
        email: username,
        password,
        code: tgCode,
        language_id: selectedLanguage?.id, // Добавляем выбранный язык
        ...formData,
      };
      await API.post("register/", payload);
      setActive("login");
      setStep("credentials");
      setTgCode("");
    } catch (err) {
      setError(err.response?.data?.detail || "Ошибка регистрации");
    }
  };

  const getFlag = (code) => {
    const flagEmoji = FLAGS[code];
    return flagEmoji ? (
      <span className="login__language-emoji" role="img" aria-label={code}>
        {flagEmoji}
      </span>
    ) : (
      <Globe className="login__language-emoji" />
    );
  };

  const getLanguageLabel = (language) =>
    getLanguageDisplayName(
      language?.language_code,
      selectedLanguage?.language_code,
      language?.language || language?.language_ru_version || language?.language_code
    );

  const getLanguageNativeLabel = (language) =>
    getLanguageNativeName(
      language?.language_code,
      language?.language || language?.language_ru_version || language?.language_code
    );

  return (
    <div className="login">
    <div className="login__theme-toggle">
        <button className="login__icon-button" id="themeToggle" aria-label="Переключить тему"  onClick={() => setDarkMode(!darkMode)}>
            {darkMode ? <Sun /> : <Moon />}
        </button>
        {languages.length > 0 && selectedLanguage && (
          <div className="login__language" ref={langRef}>
            <button
              className="login__icon-button login__icon-button--language"
              onClick={() => setIsLangOpen(!isLangOpen)}
              aria-label={t('modal.selectLanguage') || 'Выбрать язык'}
            >
              <span className="login__language-code">{selectedLanguage.language_code}</span>
            </button>
            {isLangOpen && (
              <div className="login__language-dropdown">
                <div className="login__language-header">
                  <Globe size={18} />
                  <span>{t('modal.selectLanguage') || 'Выберите язык'}</span>
                </div>
                <div className="login__language-list">
                  {languages.map((lang) => (
                    <button
                      key={lang.id}
                      className={`login__language-item ${selectedLanguage.language_code === lang.language_code ? 'login__language-item--active' : ''}`}
                      onClick={() => {
                        setSelectedLanguage(lang);
                        setIsLangOpen(false);
                      }}
                    >
                      <div className="login__language-flag">
                        {getFlag(lang.language_code)}
                      </div>
                      <div className="login__language-info">
                        <span className="login__language-name">{getLanguageLabel(lang)}</span>
                        <span className="login__language-native">
                          {getLanguageNativeLabel(lang) === getLanguageLabel(lang)
                            ? lang.language_code
                            : getLanguageNativeLabel(lang)}
                        </span>
                      </div>
                      {selectedLanguage.language_code === lang.language_code && (
                        <Check size={18} className="login__language-check" />
                      )}
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
    </div>

    <div className="login__container">
        <div className="login__card">
            {step !== "data" && (
              <div>
              <div className="login__logo-wrapper">
                <div className="login__logo">
                  <Crown className="login__brand-icon" />
                </div>
              </div>
              
                <h1 className="login__title">Клуб Альберта</h1>

                {active === "login" && (
                  <p
                    className="login__subtitle"
                    onClick={() => {
                      setActive("signup");
                      setStep("credentials");
                    }}
                  >
                    Нет аккаунта клуба? Создать аккаунт
                  </p>
                )}
                {active === "signup" && (
                  <p
                    className="login__subtitle"
                    onClick={() => {
                      setActive("login");
                      setStep("credentials");
                    }}
                  >
                    Уже есть аккаунт клуба? Войти
                  </p>
                )}
                </div>
            )}

            {active === "login" && (
              <form className="login__form" autoComplete="off" onSubmit={handleLogin}>
                <div className="login__field">
                  <label className="login__label">Введите почту</label>
                  <input 
                      type="email" 
                      className="login__input login__input--with-action"
                      autoComplete="off"
                      value={username}
                      onChange={(e) => setUsername(e.target.value)}
                      placeholder="user123@gmail.com"
                      required
                  />
                </div>
                <div className="login__field">
                  <label className="login__label">Введите пароль</label>
                  <input 
                      type="password" 
                      className="login__input" 
                      autoComplete="off"
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      placeholder="qwerty123"
                      required
                  />
                </div>
                {error && <div className="login__message login__message--error">{error}</div>}

                <button type="submit" className="login__button login__button--primary">
                    Войти
                </button>
                <div className="login__divider">
                    <span>или</span>
                </div>
                <button type="button" className="login__button login__button--secondary"  onClick={() => { setActive("loginTelegram"); setStep("credentials"); }} >
                    <svg viewBox="0 0 24 24" fill="currentColor">
                        <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm4.64 6.8c-.15 1.58-.8 5.42-1.13 7.19-.14.75-.42 1-.68 1.03-.58.05-1.02-.38-1.58-.75-.88-.58-1.38-.94-2.23-1.5-.99-.65-.35-1.01.22-1.59.15-.15 2.71-2.48 2.76-2.69a.2.2 0 0 0-.05-.18c-.06-.05-.14-.03-.21-.02-.09.02-1.49.95-4.22 2.79-.4.27-.76.41-1.08.4-.36-.01-1.04-.2-1.55-.37-.63-.2-1.12-.31-1.08-.66.02-.18.27-.36.74-.55 2.92-1.27 4.86-2.11 5.83-2.51 2.78-1.16 3.35-1.36 3.73-1.36.08 0 .27.02.39.12.1.08.13.19.14.27-.01.06.01.24 0 .38z"/>
                    </svg>
                    Войти через Telegram
                </button>

              </form>
            )}
            
            {active === "loginTelegram" && (
              <form className="login__form" autoComplete="off" onSubmit={handleTelegramLogin}>
                <div className="login__field">
                  <label className="login__label">Введите код из Telegram</label>
                  <div className="login__input-action">
                    <input
                        type="text"
                        className="login__input login__input--with-action"
                        autoComplete="off"
                        inputMode="numeric"
                        pattern="\d*"
                        minLength="6"
                        maxLength="6"
                        value={tgCode}
                        onChange={(e) => setTgCode(e.target.value.replace(/\D/g, ""))}
                        placeholder="123456"
                        required
                    />
                    {tgLink && (
                      <a
                        href={tgLink}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="login__resend-button"
                      >
                        Получить
                      </a>
                    )}
                  </div>
                  {error && <div className="login__message login__message--error">{error}</div>}

                <button type="submit" className="login__button login__button--primary">
                    Войти
                </button>
                <div className="login__divider">
                    <span>или</span>
                </div>
                <button type="button" className="login__button login__button--secondary"  onClick={() => { setActive("login"); setStep("credentials"); }}>
                    Войти через почту
                </button>
                </div>
              </form>
            )}

            {active === "restore" && (
              <form className="login__form" autoComplete="off" onSubmit={handleSendResetLink}>
                <div className="login__field">
                  <label className="login__label">{t("auth.email")}</label>
                  <input
                    type="email"
                    className="login__input"
                    autoComplete="off"
                    value={restoreEmail}
                    onChange={(e) => setRestoreEmail(e.target.value)}
                    placeholder={t("auth.emailPlaceholder")}
                    required
                  />
                </div>

                {restoreError && <div className="login__message login__message--error">{restoreError}</div>}
                {restoreMessage && <div className="login__message login__message--success">{restoreMessage}</div>}

                <button type="submit" className="login__button login__button--primary" disabled={sendingReset}>
                  {sendingReset ? t("auth.sendingLink") : t("auth.sendResetLink")}
                </button>
                <div className="login__divider">
                  <span>{t("auth.or")}</span>
                </div>
                <button type="button" className="login__button login__button--secondary" onClick={() => setActive("login")}>
                  {t("auth.backToLogin")}
                </button>
              </form>
            )}

            {active === "signup" && step === "credentials" && (
          
              <form className="login__form" autoComplete="off" onSubmit={handleInitialSignup}>
                <div className="login__field">
                  <label className="login__label">Введите почту</label>
                  <input 
                      type="email" 
                      className="login__input"
                      autoComplete="off"
                      value={username}
                      onChange={(e) => setUsername(e.target.value)}
                      placeholder="user123@gmail.com"
                      required
                  />
                </div>
                <div className="login__field">
                  <label className="login__label">Введите пароль</label>
                  <input 
                      type="password" 
                      className="login__input" 
                      autoComplete="off"
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      placeholder="qwerty123"
                      required
                  />
                </div>
                
                    <div className="login__field">
                      <label className="login__label">Введите код из Telegram</label>
                      <div className="login__input-action">
                        <input
                            type="text"
                            className="login__input login__input--with-action"
                            autoComplete="off"
                            inputMode="numeric"
                            pattern="\d*"
                            minLength="6"
                            maxLength="6"
                            value={tgCode}
                            onChange={(e) => setTgCode(e.target.value.replace(/\D/g, ""))}
                            placeholder="123456"
                            required
                        />

                        {tgLink && (
                          <a
                            href={tgLink}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="login__resend-button login__resend-button--secondary"
                          >
                            Получить
                          </a>
                        )}
                      </div>
                      </div>
                {error && <div className="login__message login__message--error">{error}</div>}

                <button type="submit" className="login__button login__button--primary">
                    Далее
                </button>
              </form>
            )}

              {active === "signup" && step === "data" && (
                <RegisterData onSubmit={handleFinalSignup} />
              )}

              {active === "login" && 
              (
                <div className="login__footer">
                  <button
                    type="button"
                    className="login__footer-link"
                    onClick={() => setActive("restore")}
                  >
                    {t("auth.restoreAccess")}
                  </button>
                </div>
              )}
              {active === "signup" && step != "data" && (
                <div className="login__footer">
                  <Link to="/" className="login__footer-link">
                    Проблемы с получением кода?
                  </Link>
                </div>

              )}
              {active === "signup" && step === "data" && (
                <div className="login__footer">
                  <Link to="/" className="login__footer-link">
                    Проблемы с заполнением данных?
                  </Link>
                </div>

              )}
        </div>
    </div>
    </div>
  );
};

export default Login;
