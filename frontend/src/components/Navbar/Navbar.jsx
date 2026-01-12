

import React, { useEffect, useState, useRef } from 'react';
import "./Navbar.scss";
import {
  Bell,
  Crown,
  LogOut,
  UserRound,
  Sun,
  Moon,
  Globe,
  ChevronDown,
  Check,
  Loader
} from "lucide-react";
import { Link, useNavigate } from 'react-router-dom';
import { useNotificationContext } from '../../contexts/NotificationContext';
import API from "../../utils/api";
import { useLanguage } from '../../contexts/LanguageContext';
import { FLAGS } from './flagConstants.jsx';
import NotificationPanel from './NotificationPanel';
import { getLanguageDisplayName, getLanguageNativeName } from '../../utils/languageNames';

const Navbar = ({ setAuth }) => {
  const { addNotification } = useNotificationContext();
  const { t, changeLanguage, currentLanguage } = useLanguage();
  const navigate = useNavigate();
  const [darkMode, setDarkMode] = useState(true);
  const [isLangOpen, setIsLangOpen] = useState(false);
  const [isNotificationOpen, setIsNotificationOpen] = useState(false);
  const [languages, setLanguages] = useState([]);
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [unreadCount, setUnreadCount] = useState(0);
  const langRef = useRef(null);

  const getFlag = (code) => {
    const flagEmoji = FLAGS[code];
    return flagEmoji ? (
      <span className="navbar__language-emoji" role="img" aria-label={code}>
        {flagEmoji}
      </span>
    ) : (
      <Globe className="navbar__language-emoji" />
    );
  };

  const getLanguageLabel = (language) =>
    getLanguageDisplayName(
      language?.language_code,
      currentLanguage?.language_code,
      language?.language || language?.language_ru_version || language?.language_code
    );

  const getLanguageNativeLabel = (language) =>
    getLanguageNativeName(
      language?.language_code,
      language?.language || language?.language_ru_version || language?.language_code
    );

  useEffect(() => {
    if (darkMode) {
      document.body.classList.add("dark");
    } else {
      document.body.classList.remove("dark");
    }
  }, [darkMode]);

  useEffect(() => {
    fetchUserData();
    fetchLanguages();
    fetchUnreadCount();

    const interval = setInterval(fetchUnreadCount, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchUserData = async () => {
    try {
      setLoading(true);
      const response = await API.get("me/");
      setUser(response.data);
    } catch (error) {
      console.error("Ошибка загрузки данных пользователя:", error);
    } finally {
      setLoading(false);
    }
  };

  const fetchLanguages = async () => {
    try {
      const response = await API.get("language/");
      setLanguages(response.data);
    } catch (error) {
      console.error("Ошибка загрузки языков:", error);
    }
  };

  const fetchUnreadCount = async () => {
    try {
      const response = await API.get("notifications/unread_count/");
      setUnreadCount(response.data.unread_count || 0);
    } catch (error) {
      console.error("Ошибка загрузки счетчика уведомлений:", error);
      if (error.response?.status === 401) {
        setUnreadCount(0);
      }
    }
  };

  useEffect(() => {
    const handleClickOutside = (event) => {
      if (langRef.current && !langRef.current.contains(event.target)) {
        setIsLangOpen(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleLanguageSelect = async (language) => {
    try {
      await changeLanguage(language);
      
      setIsLangOpen(false);
      
      setUser(prev => ({
        ...prev,
        language: language
      }));

      addNotification(
        t('notifications.languageChanged', {
          language: getLanguageDisplayName(
            language?.language_code,
            language?.language_code,
            language?.language || language?.language_ru_version || language?.language_code
          )
        }), 
        'success', 
        3000
      );
    } catch (error) {
      console.error("Ошибка изменения языка:", error);
      addNotification(t('notifications.errorLanguageChange'), 'error', 3000);
    }
  };

  const handleLogout = async () => {
    try {
      await fetch("/api/logout/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${localStorage.getItem("access")}`,
        },
        body: JSON.stringify({
          refresh: localStorage.getItem("refresh"),
        }),
      });

      localStorage.removeItem("access");
      localStorage.removeItem("refresh");
      setAuth(false);
      navigate("/login");
    } catch (error) {
      console.error("Ошибка выхода:", error);
    }
  };

  if (loading || !user || !currentLanguage) {
    return (
      <header className="navbar">
        <div className="navbar__container">
          <Link to="/">
            <div className="navbar__left">
              <div className="navbar__brand">
                <Crown className="navbar__brand-icon" />
              </div>
              <span className="navbar__title">Загрузка...</span>
            </div>
          </Link>
          <div className="navbar__right">
            <Loader className="navbar__spinner" size={24} />
          </div>
        </div>
      </header>
    );
  }

  return (
    <header className="navbar">
      <div className="navbar__container">
        <Link to="/">
          <div className="navbar__left">
            <div className="navbar__brand">
              <Crown className="navbar__brand-icon" />
            </div>
            <span className="navbar__title">{t('nav.clubTitle')}</span>
          </div>
        </Link>

        <div className="navbar__right">
          <div className="navbar__item">
            <button 
              className="navbar__icon-button navbar__icon-button--theme" 
              id="themeToggle" 
              aria-label={t('settings.theme')}
              onClick={() => setDarkMode(!darkMode)}
            >
              {darkMode ? <Sun /> : <Moon />}
            </button>
          </div>

          <div className="navbar__item" ref={langRef}>
            <button 
              className="navbar__icon-button navbar__icon-button--language" 
              onClick={() => setIsLangOpen(!isLangOpen)}
              aria-label={t('modal.selectLanguage')}
            >

              <span className="navbar__language-code">{currentLanguage.language_code}</span>

            </button>

            {isLangOpen && (
              <div className="navbar__language-dropdown">
                <div className="navbar__language-header">
                  <Globe size={18} />
                  <span>{t('modal.selectLanguage')}</span>
                </div>
                <div className="navbar__language-list">
                  {languages.map((lang) => (
                    <button
                      key={lang.id}
                      className={`navbar__language-item ${currentLanguage.language_code === lang.language_code ? 'navbar__language-item--active' : ''}`}
                      onClick={() => handleLanguageSelect(lang)}
                    >
                      <div className="navbar__language-flag">
                        {getFlag(lang.language_code)}
                      </div>
                      <div className="navbar__language-info">
                        <span className="navbar__language-name">{getLanguageLabel(lang)}</span>
                        <span className="navbar__language-native">
                          {getLanguageNativeLabel(lang) === getLanguageLabel(lang)
                            ? lang.language_code
                            : getLanguageNativeLabel(lang)}
                        </span>
                      </div>
                      {currentLanguage.language_code === lang.language_code && (
                        <Check size={18} className="navbar__language-check" />
                      )}
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>

          <div className="navbar__item">
            <button
              className="navbar__icon-button"
              aria-label={t('nav.notifications')}
              onClick={() => setIsNotificationOpen(!isNotificationOpen)}
            >
              <Bell size={22} className="navbar__notification-icon" />
            </button>
            {unreadCount > 0 && (
              <div className="navbar__notification-badge">{unreadCount}</div>
            )}
          </div>

          <div className="navbar__avatar">
            <button 
              className="navbar__icon-button" 
              onClick={() => navigate("/profile")}
              aria-label={t('nav.profile')}
            >
              <UserRound size={22} />
            </button>   
          </div>

          <div className="navbar__item">
            <button 
              className="navbar__icon-button" 
              onClick={handleLogout}
              aria-label={t('common.logout')}
            >
              <LogOut size={22} />
            </button>
          </div>
        </div>
      </div>

      <NotificationPanel
        isOpen={isNotificationOpen}
        onClose={() => {
          setIsNotificationOpen(false);
          fetchUnreadCount(); // Обновляем счетчик при закрытии панели
        }}
        onNotificationRead={fetchUnreadCount}
      />
    </header>
  );
};

export default Navbar;
