import React, { useState, useEffect, useMemo } from 'react';
import './PaymentModal.scss';
import { X, CreditCard, Wallet, DollarSign, Euro, Loader } from 'lucide-react';
import API from '../../utils/api';
import { useLanguage } from '../../contexts/LanguageContext';

const PaymentModal = ({ isOpen, onClose, course }) => {
  const { currentLanguage, t } = useLanguage();
  const [paymentMethods, setPaymentMethods] = useState([]);
  const [selectedMethod, setSelectedMethod] = useState(null);
  const [selectedProvider, setSelectedProvider] = useState('TOCHKA');
  const [selectedCurrency, setSelectedCurrency] = useState('RUB');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [creating, setCreating] = useState(false);
  const [promoCode, setPromoCode] = useState('');
  const [agreedToTerms, setAgreedToTerms] = useState(false);

  const providers = useMemo(() => ([
    { code: 'TOCHKA', name: t('payment.providerTochka') || 'Точка Банк (Карты РФ)', icon: '🏦' },
    { code: 'CRYPTO_PAY', name: t('payment.providerCrypto') || 'Crypto Pay (Криптовалюта)', icon: '₿' },
    { code: 'LAVA', name: t('payment.providerLava') || 'Lava.top (Международные)', icon: '💳' }
  ]), [t]);

  const orderedProviders = useMemo(() => {
    const isRussian = currentLanguage?.language_code === 'RU';
    const order = isRussian
      ? ['TOCHKA', 'CRYPTO_PAY', 'LAVA']
      : ['LAVA', 'CRYPTO_PAY', 'TOCHKA'];
    const byCode = new Map(providers.map((provider) => [provider.code, provider]));
    return order.map((code) => byCode.get(code)).filter(Boolean);
  }, [currentLanguage?.language_code, providers]);

  const currencies = useMemo(() => ({
    TOCHKA: [
      { code: 'RUB', name: t('payment.currencyRub') || 'Рубли', icon: '₽' }
    ],
    LAVA: [
      { code: 'RUB', name: t('payment.currencyRub') || 'Рубли', icon: '₽' },
      { code: 'USD', name: t('payment.currencyUsd') || 'Доллары', icon: <DollarSign size={20} /> },
      { code: 'EUR', name: t('payment.currencyEur') || 'Евро', icon: <Euro size={20} /> }
    ],
    CRYPTO_PAY: [
      { code: 'USDT', name: t('payment.currencyUsdt') || 'USDT (Tether)', icon: '₮' },
      { code: 'TON', name: t('payment.currencyTon') || 'Toncoin', icon: '💎' },
      { code: 'BTC', name: t('payment.currencyBtc') || 'Bitcoin', icon: '₿' },
      { code: 'ETH', name: t('payment.currencyEth') || 'Ethereum', icon: 'Ξ' }
    ]
  }), [t]);

  useEffect(() => {
    if (!isOpen || orderedProviders.length === 0) {
      return;
    }

    const defaultProvider = orderedProviders[0].code;
    const defaultCurrency = currencies[defaultProvider][0]?.code || 'RUB';

    setSelectedProvider(defaultProvider);
    setSelectedCurrency(defaultCurrency);
    setSelectedMethod(null);
  }, [isOpen, orderedProviders]);

  useEffect(() => {
    if (isOpen) {
      fetchPaymentMethods();
    }
  }, [isOpen, selectedProvider, selectedCurrency]);

  const fetchPaymentMethods = async () => {
    try {
      setLoading(true);
      setError('');
      const response = await API.get(`payments/methods/by_currency/?currency=${selectedCurrency}`);

      // Фильтруем по выбранному провайдеру
      const filteredMethods = response.data.filter(method => method.provider === selectedProvider);
      setPaymentMethods(filteredMethods);

      // Автоматически выбираем первый метод
      if (filteredMethods.length > 0) {
        setSelectedMethod(filteredMethods[0]);
      } else {
        setSelectedMethod(null);
      }
    } catch (err) {
      console.error('Error fetching payment methods:', err);
      setError(t('payment.loadError') || 'Не удалось загрузить способы оплаты');
    } finally {
      setLoading(false);
    }
  };

  const handlePayment = async () => {
    if (!selectedMethod) {
      setError(t('payment.selectMethodError') || 'Выберите способ оплаты');
      return;
    }

    try {
      setCreating(true);
      setError('');

      const response = await API.post('payments/transactions/create_payment/', {
        course_id: course.id,
        payment_method_id: selectedMethod.id,
        periodicity: 'ONE_TIME'
      });

      // Перенаправляем на страницу оплаты
      if (response.data.payment_url) {
        window.location.href = response.data.payment_url;
      } else {
        setError(t('payment.noPaymentUrl') || 'Не получена ссылка на оплату');
      }

    } catch (err) {
      console.error('Error creating payment:', err);
      setError(err.response?.data?.error || t('payment.createError') || 'Ошибка при создании платежа');
    } finally {
      setCreating(false);
    }
  };

  const getPaymentIcon = (provider) => {
    switch (provider) {
      case 'BANK131':
      case 'SMART_GLOCAL':
        return <CreditCard size={24} />;
      case 'PAY2ME':
        return <Wallet size={24} />;
      case 'UNLIMINT':
      case 'PAYPAL':
      case 'STRIPE':
        return <CreditCard size={24} />;
      default:
        return <CreditCard size={24} />;
    }
  };

  if (!isOpen) return null;

  return (
    <>
      <div className="payment-modal__overlay" onClick={onClose} />

      <div className="payment-modal">
        <div className="payment-modal__header">
          <h2 className="payment-modal__title">{t('payment.title') || 'Оплата курса'}</h2>
          <button className="payment-modal__close" onClick={onClose}>
            <X size={24} />
          </button>
        </div>

        <div className="payment-modal__body">
          <div className="payment-modal__course">
          {course.photo && (
            <img src={course.photo} alt={course.title} className="payment-modal__course-image" />
          )}
          <div className="payment-modal__course-details">
            <h3>{course.title}</h3>
            <p className="payment-modal__course-price">{course.price} ₽</p>
          </div>
        </div>

        <div className="payment-modal__provider">
          <label className="payment-modal__label">{t('payment.providerLabel') || t('payment.paymentMethod') || 'Способ оплаты'}:</label>
          <div className="payment-modal__provider-buttons">
            {orderedProviders.map((provider) => (
              <button
                key={provider.code}
                className={`payment-modal__provider-button ${selectedProvider === provider.code ? 'payment-modal__provider-button--active' : ''}`}
                onClick={() => {
                  setSelectedProvider(provider.code);
                  setSelectedCurrency(currencies[provider.code][0].code);
                  setSelectedMethod(null);
                }}
              >
                <span className="payment-modal__provider-icon">{provider.icon}</span>
                <span>{provider.name}</span>
              </button>
            ))}
          </div>
        </div>

        <div className="payment-modal__currency">
          <label className="payment-modal__label">{t('payment.currencyLabel') || 'Валюта оплаты'}:</label>
          <div className="payment-modal__currency-buttons">
            {currencies[selectedProvider].map((currency) => (
              <button
                key={currency.code}
                className={`payment-modal__currency-button ${selectedCurrency === currency.code ? 'payment-modal__currency-button--active' : ''}`}
                onClick={() => {
                  setSelectedCurrency(currency.code);
                  setSelectedMethod(null);
                }}
              >
                <span className="payment-modal__currency-icon">{currency.icon}</span>
                <span>{currency.name}</span>
              </button>
            ))}
          </div>
        </div>

        <div className="payment-modal__promo">
          <label className="payment-modal__label" htmlFor="payment-promo">{t('payment.promoLabel') || 'Промокод'}:</label>
          <input
            id="payment-promo"
            className="payment-modal__promo-input"
            type="text"
            value={promoCode}
            onChange={(e) => setPromoCode(e.target.value)}
            placeholder={t('payment.promoPlaceholder') || 'Введите промокод'}
            autoComplete="off"
          />
          <p className="payment-modal__promo-hint">{t('payment.promoHint') || 'Если у вас есть промокод, введите его здесь.'}</p>
        </div>

        <div className="payment-modal__methods">
          <label className="payment-modal__label">{t('payment.methodLabel') || t('payment.paymentMethod') || 'Способ оплаты'}:</label>

          {loading ? (
            <div className="payment-modal__loading">
              <Loader className="payment-modal__spinner" size={32} />
              <p>{t('payment.loadingMethods') || 'Загрузка способов оплаты...'}</p>
            </div>
          ) : paymentMethods.length === 0 ? (
            <div className="payment-modal__empty">
              <p>{t('payment.noMethods') || 'Нет доступных способов оплаты для выбранной валюты'}</p>
            </div>
          ) : (
            <div className="payment-modal__methods-list">
              {paymentMethods.map((method) => (
                <div
                  key={method.id}
                  className={`payment-modal__method ${selectedMethod?.id === method.id ? 'payment-modal__method--selected' : ''}`}
                  onClick={() => setSelectedMethod(method)}
                >
                  <div className="payment-modal__method-icon">
                    {getPaymentIcon(method.provider)}
                  </div>
                  <div className="payment-modal__method-info">
                    <h4>{method.name}</h4>
                    {method.description && (
                      <p className="payment-modal__method-description">{method.description}</p>
                    )}
                  </div>
                  <div className="payment-modal__method-radio">
                    <div className={`payment-modal__radio-dot ${selectedMethod?.id === method.id ? 'payment-modal__radio-dot--active' : ''}`} />
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

          <div className="payment-modal__terms">
            <label className="payment-modal__terms-checkbox">
              <input
                type="checkbox"
                checked={agreedToTerms}
                onChange={(e) => setAgreedToTerms(e.target.checked)}
                className="payment-modal__terms-input"
              />
              <span className="payment-modal__terms-custom" />
              <span className="payment-modal__terms-text">
                {t('payment.agreePrefix') || 'Я согласен с'}{" "}
                <a className="payment-modal__terms-link" href="/privacy" target="_blank" rel="noreferrer">
                  {t('payment.privacyPolicy') || 'политикой конфиденциальности'}
                </a>{" "}
                {t('payment.agreeJoiner') || 'и'}{" "}
                <a className="payment-modal__terms-link" href="/terms" target="_blank" rel="noreferrer">
                  {t('payment.termsOfUse') || 'условиями использования'}
                </a>
              </span>
            </label>
          </div>

          {error && (
            <div className="payment-modal__error">
              {error}
            </div>
          )}
        </div>

        <div className="payment-modal__footer">
          <button
            className="payment-modal__button payment-modal__button--cancel"
            onClick={onClose}
            disabled={creating}
          >
            {t('common.cancel') || 'Отмена'}
          </button>
          <button
            className="payment-modal__button payment-modal__button--submit"
            onClick={handlePayment}
            disabled={!selectedMethod || creating || !agreedToTerms}
          >
            {creating ? (
              <>
                <Loader className="payment-modal__spinner" size={20} />
                {t('payment.creatingPayment') || 'Создание платежа...'}
              </>
            ) : (
              `${t('payment.pay') || 'Оплатить'} ${course.price} ${selectedCurrency === 'RUB' ? '₽' : selectedCurrency}`
            )}
          </button>
        </div>
      </div>
    </>
  );
};

export default PaymentModal;
