// Profile.jsx
import React, { useEffect, useState } from "react";
import "./Profile.scss";
import {
  ChevronRight,
  Headphones,
  Lightbulb,
  AlertTriangle,
  Trash2,
  Save,
  Loader
} from "lucide-react";
import Select from "react-select";
import API from "../../utils/api";
import { useLanguage } from '../../contexts/LanguageContext';
import { useNotificationContext } from '../../contexts/NotificationContext';
import TransactionHistory from "./TransactionHistory";

const Profile = () => {
  const { t } = useLanguage();
  const { addNotification } = useNotificationContext();
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [user, setUser] = useState(null);

  const options = [
    { value: "male", label: t('profile.male') },
    { value: "female", label: t('profile.female') },
    { value: "other", label: t('profile.other') },
  ];

  const [formData, setFormData] = useState({
    name: "",
    gender: null,
    city: "",
    country: "",
    phone: "",
  });

  const [cardInfo, setCardInfo] = useState({
    brand: "visa",
    masked: "4400 **** **** 1234",
    holder: "Альберт Гений",
  });

  const transactions = [
    { name: "Курс перезагрузка", date: "12.10.2025", amount: -4990 },
    { name: "Курс финансовая грамотность", date: "11.10.2025", amount: -2990 },
    { name: "Курс начало психологии", date: "10.10.2025", amount: -10000 },
  ];

  // Загрузка данных пользователя при монтировании компонента
  useEffect(() => {
    fetchUserData();
  }, []);

  const fetchUserData = async () => {
    try {
      setLoading(true);
      const response = await API.get("me/");
      setUser(response.data);
      
      // Предзаполнение формы данными пользователя
      const genderOption = options.find(opt => opt.value === response.data.gender);
      
      setFormData({
        name: response.data.first_name || response.data.email || "",
        gender: genderOption || null,
        city: response.data.city || "",
        country: response.data.country || "",
        phone: response.data.phone || "",
      });
    } catch (error) {
      console.error("Ошибка загрузки данных:", error);
    } finally {
      setLoading(false);
    }
  };

  const handleCustomChange = (field, value) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    try {
      setSaving(true);

      const dataToSend = {
        first_name: formData.name,
        gender: formData.gender?.value,
        city: formData.city,
        country: formData.country,
        phone: formData.phone,
      };

      const response = await API.patch("me/", dataToSend);

      // Обновляем локальное состояние пользователя с данными от сервера
      setUser(response.data);

      // Обновляем форму с актуальными данными
      const genderOption = options.find(opt => opt.value === response.data.gender);
      setFormData({
        name: response.data.first_name || response.data.email || "",
        gender: genderOption || null,
        city: response.data.city || "",
        country: response.data.country || "",
        phone: response.data.phone || "",
      });

      // Показываем уведомление об успехе
      addNotification(
        t('notifications.dataUpdated') || 'Данные успешно обновлены',
        'success',
        3000
      );
    } catch (error) {
      console.error("Ошибка сохранения:", error);

      // Показываем уведомление об ошибке
      const errorMessage = error.response?.data?.message ||
                          error.response?.data?.error ||
                          t('notifications.errorSaving') ||
                          'Ошибка при сохранении данных';

      addNotification(errorMessage, 'error', 4000);
    } finally {
      setSaving(false);
    }
  };

  const isFormValid =
    formData.name.trim() &&
    formData.gender &&
    formData.city.trim() &&
    formData.country.trim() &&
    formData.phone.trim();

  const customSelectStyles = {
    control: (base, state) => ({
      ...base,
      borderRadius: "16px",
      border: `2px solid ${state.isFocused ? '#3b82f6' : 'var(--course-border)'}`,
      background: state.isFocused ? 'var(--card-bg)' : 'var(--stat-bg)',
      padding: "8px 12px",
      minHeight: "54px",
      boxShadow: state.isFocused ? '0 0 0 4px rgba(59, 130, 246, 0.1)' : 'none',
      transition: "all 0.3s ease",
      "&:hover": {
        borderColor: state.isFocused ? '#3b82f6' : 'var(--course-border)',
      },
    }),
    singleValue: (base) => ({
      ...base,
      color: "var(--text-primary)",
      fontSize: "15px",
    }),
    placeholder: (base) => ({
      ...base,
      color: "var(--text-tertiary)",
      fontSize: "15px",
    }),
    menu: (base) => ({
      ...base,
      background: "var(--bg-gradient-via)",
      border: "1px solid var(--card-border)",
      borderRadius: "12px",
      boxShadow: "0 10px 25px rgba(0, 0, 0, 0.1)",
      overflow: "hidden",
      marginTop: "8px",
    }),
    menuList: (base) => ({
      ...base,
      background: "var(--bg-gradient-via)",
      padding: "4px",
    }),
    option: (base, state) => ({
      ...base,
      background: state.isSelected 
        ? "linear-gradient(135deg, rgba(59, 130, 246, 0.1), rgba(79, 70, 229, 0.1))"
        : state.isFocused 
        ? "var(--stat-bg)" 
        : "var(--bg-gradient-via)",
      color: "var(--text-primary)",
      padding: "12px 16px",
      cursor: "pointer",
      borderRadius: "8px",
      transition: "all 0.2s ease",
    }),
    indicatorSeparator: () => ({
      display: "none",
    }),
    dropdownIndicator: (base) => ({
      ...base,
      color: "var(--text-tertiary)",
    }),
  };

  if (loading) {
    return (
      <div className="profile-content container">
        <div className="loading-container">
          <Loader className="spinner" size={40} />
          <p>{t('common.loading')}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="profile-content container">
      <div className="profile-card3">
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label className="form-label">{t('profile.name')}</label>
            <input 
              type="text" 
              className="form-input" 
              value={formData.name}
              onChange={(e) => handleCustomChange("name", e.target.value)}
              placeholder={t('profile.enterName')}
              required
              minLength="2"
              maxLength="36"
            />
          </div>

          <div className="form-group">
            <label className="form-label">{t('profile.selectGender')}</label>
            <Select
              options={options}
              placeholder={t('profile.selectGender')}
              value={formData.gender}
              className="form-input3"
              onChange={(selected) => handleCustomChange("gender", selected)}
              styles={customSelectStyles}
            />
          </div>

          <div className="form-group">
            <label className="form-label">{t('profile.country')}</label>
            <input 
              type="text" 
              className="form-input" 
              value={formData.country}
              onChange={(e) => handleCustomChange("country", e.target.value)}
              placeholder={t('profile.enterCountry')}
              required
              minLength="2"
              maxLength="50"
            />
          </div>

          <div className="form-group">
            <label className="form-label">{t('profile.city')}</label>
            <input 
              type="text" 
              className="form-input" 
              value={formData.city}
              onChange={(e) => handleCustomChange("city", e.target.value)}
              placeholder={t('profile.enterCity')}
              required
              minLength="2"
              maxLength="50"
            />
          </div>

          <div className="form-group">
            <label className="form-label">{t('profile.phone')}</label>
            <input 
              type="tel" 
              className="form-input" 
              value={formData.phone}
              onChange={(e) => handleCustomChange("phone", e.target.value)}
              placeholder={t('profile.enterPhone')}
              required
              minLength="8"
              maxLength="15"
            />
          </div>

          <button 
            type="submit" 
            className={`save-button ${isFormValid && !saving ? 'active' : ''}`}
            disabled={!isFormValid || saving}
          >
            {saving ? (
              <>
                <Loader className="spinner-small" size={18} />
                {t('common.saving')}
              </>
            ) : (
              <>
                <Save size={18} />
                {t('common.save')}
              </>
            )}
          </button>
        </form>
      </div>

      <div>
        <div className="profile-right">
          <div 
            className="section-header profile-card2" 
            onClick={() => setIsModalOpen(true)}
          >
            <h2 className="section-title-profile">{t('support.title')}</h2>
            <button className="section-link">
              <ChevronRight size={20} />
            </button>
          </div>
          
          <div className="profile-card">
            <div className="payment-card">
              <div className="card-header">
                <div className="card-type">{cardInfo.brand.toUpperCase()}</div>
                <div className="card-logo">💳</div>
              </div>
              <div className="card-number">{cardInfo.masked}</div>
              <div className="card-footer">
                <div>
                  <div className="card-holder">{t('profile.cardHolder')}</div>
                  <div className="card-name">{cardInfo.holder}</div>
                </div>
                <div className="card-actions">
                  <button 
                    className="card-action-btn" 
                    title={t('common.delete')}
                    onClick={() => setIsDeleteModalOpen(true)}
                  >
                    <Trash2 size={16} />
                  </button>
                </div>
              </div>
            </div>
{/* 
            <div className="section-header">
              <h2 className="section-title-profile">{t('profile.transactionHistory')}</h2>
            </div> */}
            <TransactionHistory />{/* 
            <div className="transaction-list">
              {transactions.map((t, index) => (
                <div key={index} className="transaction-item">
                  <div className="transaction-info">
                    <div className="transaction-title">{t.name}</div>
                    <div className="transaction-date">{t.date}</div>
                  </div>
                  <div className="transaction-amount">{t.amount} ₽</div>
                </div>
              ))}
            </div> */}
          </div>
        </div>
      </div>

      {/* Модальное окно поддержки */}
      {isModalOpen && (
        <div className="modal-overlay" onClick={() => setIsModalOpen(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <button 
              className="modal-close"
              onClick={() => setIsModalOpen(false)}
            >
              ×
            </button>
            
            <div className="modal-support" onClick={() => window.open('mailto:support@example.com', '_blank')}>
              <div className="modal-icon">
                <Headphones />
              </div>
              <h3>{t('support.general')}</h3>
            </div>
            
            <div className="modal-support" onClick={() => window.open('mailto:ideas@example.com', '_blank')}>
              <div className="modal-icon2">
                <Lightbulb />
              </div>
              <h3>{t('support.idea')}</h3>
            </div>
            
            <div className="modal-support" onClick={() => window.open('mailto:complaints@example.com', '_blank')}>
              <div className="modal-icon3">
                <AlertTriangle />
              </div>
              <h3>{t('support.complaint')}</h3>
            </div>
          </div>
        </div>
      )}

      {/* Модальное окно удаления карты */}
      {isDeleteModalOpen && (
        <div className="modal-overlay" onClick={() => setIsDeleteModalOpen(false)}>
          <div className="modal-content modal-delete" onClick={(e) => e.stopPropagation()}>
            <h2>{t('modal.deleteCardTitle')}</h2>
            <p>{t('modal.deleteCardDesc')}</p>
            <div className="card-preview">
              <p className="card-number">{cardInfo.masked}</p>
              <p className="card-holder">{cardInfo.holder}</p>
            </div>

            <div className="modal-actions">
              <button
                className="confirm-btn"
                onClick={() => {
                  setCardInfo(null);
                  setIsDeleteModalOpen(false);
                }}
              >
                {t('modal.confirmDelete')}
              </button>
              <button
                className="close-btn-card"
                onClick={() => setIsDeleteModalOpen(false)}
              >
                {t('common.cancel')}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Profile;
