import React, { useEffect, useMemo, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import API from "../utils/api";
import { loadTranslationsForLanguage, translateKey } from "../utils/translationLoader";
import "../components/Login/Login.scss";

const ResetPasswordPage = () => {
  const [searchParams] = useSearchParams();
  const token = searchParams.get("token");
  const lang = searchParams.get("lang") || "EN";
  const navigate = useNavigate();

  const [uiTranslations, setUiTranslations] = useState({});
  const [password, setPassword] = useState("");
  const [passwordConfirm, setPasswordConfirm] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    (async () => {
      const translations = await loadTranslationsForLanguage(lang);
      setUiTranslations(translations);
    })();
  }, [lang]);

  const t = useMemo(
    () => (key, params = {}) => translateKey(uiTranslations, key, params),
    [uiTranslations]
  );

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError("");
    setSuccess("");

    if (!token) {
      setError(t("auth.missingToken"));
      return;
    }

    if (password !== passwordConfirm) {
      setError(t("auth.passwordMismatch"));
      return;
    }

    try {
      setSubmitting(true);
      const response = await API.post("password-reset/confirm/", {
        token,
        password,
        password_confirm: passwordConfirm
      });

      if (response?.data?.message === "password_updated") {
        setSuccess(t("auth.resetPasswordSuccess"));
        setTimeout(() => navigate("/login"), 1200);
      } else {
        setSuccess(t("auth.resetPasswordSuccess"));
      }
    } catch (err) {
      const errorKey = err.response?.data?.error;
      if (errorKey === "invalid_or_expired_token") {
        setError(t("auth.invalidOrExpiredToken"));
      } else if (errorKey === "passwords_do_not_match") {
        setError(t("auth.passwordMismatch"));
      } else {
        setError(t("auth.resetPasswordError"));
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="login">
      <div className="login__container">
        <div className="login__card">
          <div>
            <h1 className="login__title">{t("auth.resetPasswordTitle")}</h1>
          </div>

          <form className="login__form" autoComplete="off" onSubmit={handleSubmit}>
            <div className="login__field">
              <label className="login__label">{t("auth.newPassword")}</label>
              <input
                type="password"
                className="login__input"
                autoComplete="new-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder={t("auth.newPasswordPlaceholder")}
                required
              />
            </div>

            <div className="login__field">
              <label className="login__label">{t("auth.confirmPassword")}</label>
              <input
                type="password"
                className="login__input"
                autoComplete="new-password"
                value={passwordConfirm}
                onChange={(e) => setPasswordConfirm(e.target.value)}
                placeholder={t("auth.confirmPasswordPlaceholder")}
                required
              />
            </div>

            {error && <div className="login__message login__message--error">{error}</div>}
            {success && <div className="login__message login__message--success">{success}</div>}

            <button type="submit" className="login__button login__button--primary" disabled={submitting}>
              {submitting ? t("auth.resettingPassword") : t("auth.resetPasswordButton")}
            </button>
            <div className="login__divider">
              <span>{t("auth.or")}</span>
            </div>
            <button type="button" className="login__button login__button--secondary" onClick={() => navigate("/login")}>
              {t("auth.backToLogin")}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};

export default ResetPasswordPage;
