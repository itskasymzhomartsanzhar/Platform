import React, { useState } from "react";
import "./RegisterData.scss";
import Select from "react-select";

const RegisterData = ({ onSubmit }) => {
  const options = [
    { value: "male", label: "Мужской" },
    { value: "female", label: "Женский" },
    { value: "other", label: "Другое" },
  ];

  const [formData, setFormData] = useState({
    name: "",
    gender: null,
    city: "",
    country: "",
    phone: "",
  });

  const handleCustomChange = (field, value) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
  };
  const handleSubmit = (e) => {
    e.preventDefault();
    if (onSubmit) onSubmit(formData);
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
      background: "var(--card-bg)",
      border: "1px solid var(--card-border)",
      borderRadius: "12px",
      boxShadow: "0 10px 25px rgba(0, 0, 0, 0.1)",
      overflow: "hidden",
      marginTop: "8px",
    }),
    menuList: (base) => ({
      ...base,
      padding: "4px",
    }),
    option: (base, state) => ({
      ...base,
      background: state.isSelected 
        ? "linear-gradient(135deg, rgba(59, 130, 246, 0.1), rgba(79, 70, 229, 0.1))"
        : state.isFocused 
        ? "var(--card-bg)" 
        : "var(--card-bg)",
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
  return (
    <div className="register-data">
      <div className="register-data__wrapper">
        <h2 className="register-data__title">Заполните данные</h2>
        <form className="register-data__form" onSubmit={handleSubmit} autoComplete="off">
          <div className="register-data__field">
            <label className="register-data__label">Имя</label>
            <input type="text" placeholder="Альберт" autoComplete="off" minLength="2" maxLength="36" value={formData.name} onChange={(e) => handleCustomChange("name", e.target.value)} className="register-data__input" required/>
          </div>
          <div className="register-data__field">
            <label className="register-data__label">Пол</label>

            <Select
              options={options}
              placeholder="Выберите пол"
              value={formData.gender}
              className="register-data__select"
              onChange={(selected) => handleCustomChange("gender", selected)}
              styles={customSelectStyles}
            />
          </div>
          <div className="register-data__field">
            <label className="register-data__label">Страна</label>
            <input type="text" placeholder="Россия" autoComplete="off" minLength="2" maxLength="50" value={formData.country} onChange={(e) => handleCustomChange("country", e.target.value)} className="register-data__input" required/>
          </div>

          <div className="register-data__field">
            <label className="register-data__label">Город</label>
            <input type="text"  placeholder="Москва"  autoComplete="off" minLength="2" maxLength="50" value={formData.city} onChange={(e) => handleCustomChange("city", e.target.value)} className="register-data__input" required/>
          </div>

          <div className="register-data__field">
            <label className="register-data__label">Телефон</label>
            <input type="tel"  placeholder="+77777777777"  autoComplete="off" minLength="8" maxLength="15" value={formData.phone} onChange={(e) => handleCustomChange("phone", e.target.value)} className="register-data__input" required/>
          </div>
        <div className="register-data__terms">
            <label className="register-data__terms-checkbox">
              <input 
                type="checkbox" 
                className="register-data__terms-input"
                checked={formData.agreedToTerms}
                onChange={(e) => handleCustomChange("agreedToTerms", e.target.checked)}
                required
              />
              <span className="register-data__terms-custom"></span>
              <span className="register-data__terms-text">
                Я согласен с{" "}
                <a 
                  href="https://example.com/terms" 
                  target="_blank" 
                  rel="noopener noreferrer"
                  className="register-data__terms-link"
                >
                  условиями пользования
                </a>
              </span>
            </label>
          </div>
          <button
            type="submit"
            className={`register-data__submit ${isFormValid ? "register-data__submit--active" : ""}`}
            disabled={!isFormValid}
          >
            Готово
          </button>
        </form>
      </div>
    </div>
  );
};

export default RegisterData;
