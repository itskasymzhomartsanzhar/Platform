import React, { useState, useEffect } from 'react';
import './NotificationPanel.scss';
import { X, Bell, Check, Clock, AlertCircle } from 'lucide-react';
import { useLanguage } from '../../contexts/LanguageContext';
import { useNotificationContext } from '../../contexts/NotificationContext';
import API from '../../utils/api';

const NotificationPanel = ({ isOpen, onClose, onNotificationRead }) => {
  const { t } = useLanguage();
  const { addNotification } = useNotificationContext();
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Загрузка уведомлений при открытии панели
  useEffect(() => {
    if (isOpen) {
      fetchNotifications();
    }
  }, [isOpen]);

  const fetchNotifications = async () => {
    setLoading(true);
    setError(null);

    try {
      console.log('Отправка запроса на получение уведомлений...');
      const response = await API.get('notifications/');

      console.log('Получено уведомлений:', response.data.length);
      setNotifications(response.data);
    } catch (err) {
      console.error('Ошибка загрузки уведомлений:', err);
      console.error('Детали ошибки:', err.response?.data);

      let errorMessage = 'Не удалось загрузить уведомления';

      if (err.response?.status === 401) {
        errorMessage = 'Сессия истекла. Войдите в систему заново.';
      } else if (err.response?.status === 404) {
        errorMessage = 'API уведомлений не найден. Проверьте настройки сервера.';
      } else if (err.response?.status === 500) {
        errorMessage = 'Ошибка сервера. Попробуйте позже.';
      } else if (!err.response) {
        errorMessage = 'Нет соединения с сервером';
      }

      setError(errorMessage);
      addNotification(errorMessage, 'error', 4000);
    } finally {
      setLoading(false);
    }
  };

  const markAsRead = async (notificationId, link = null) => {
    try {
      await API.post(`notifications/${notificationId}/mark_as_read/`);

      // Обновить локальное состояние
      setNotifications(prevNotifications =>
        prevNotifications.map(notif =>
          notif.id === notificationId
            ? { ...notif, is_read: true, read_at: new Date().toISOString() }
            : notif
        )
      );

      // Обновить счетчик в родительском компоненте
      if (onNotificationRead) {
        onNotificationRead();
      }

      // Перейти по ссылке, если она есть
      if (link) {
        // Проверяем, внутренняя это ссылка или внешняя
        if (link.startsWith('/')) {
          // Внутренняя ссылка - используем React Router (если есть)
          window.location.href = link;
        } else if (link.startsWith('http')) {
          // Внешняя ссылка - открываем в новой вкладке
          window.open(link, '_blank', 'noopener,noreferrer');
        }
      }
    } catch (err) {
      console.error('Ошибка при отметке уведомления:', err);
      addNotification('Не удалось отметить уведомление как прочитанное', 'error', 3000);
    }
  };

  const markAllAsRead = async () => {
    try {
      console.log('Отметка всех уведомлений как прочитанных...');
      const response = await API.post('notifications/mark_all_as_read/');

      console.log('Все уведомления отмечены как прочитанные');
      // Обновить все уведомления как прочитанные
      setNotifications(prevNotifications =>
        prevNotifications.map(notif => ({
          ...notif,
          is_read: true,
          read_at: new Date().toISOString()
        }))
      );

      // Обновить счетчик в родительском компоненте
      if (onNotificationRead) {
        onNotificationRead();
      }

      // Показать успешное уведомление
      const markedCount = response.data.marked_count || 0;
      if (markedCount > 0) {
        addNotification(`Отмечено ${markedCount} уведомлений как прочитанные`, 'success', 3000);
      }
    } catch (err) {
      console.error('Ошибка при отметке всех уведомлений:', err);
      const errorMessage = 'Не удалось отметить уведомления как прочитанные';
      setError(errorMessage);
      addNotification(errorMessage, 'error', 3000);
    }
  };

  const getNotificationIcon = (type) => {
    switch (type) {
      case 'success':
        return <Check size={20} />;
      case 'info':
        return <Bell size={20} />;
      case 'warning':
        return <AlertCircle size={20} />;
      case 'error':
        return <AlertCircle size={20} />;
      default:
        return <Clock size={20} />;
    }
  };

  const unreadCount = notifications.filter(n => !n.is_read).length;

  return (
    <>
      <div
        className={`notification-panel__overlay ${isOpen ? 'notification-panel__overlay--active' : ''}`}
        onClick={onClose}
      />

      <div className={`notification-panel ${isOpen ? 'notification-panel--open' : ''}`}>
        <div className="notification-panel__header">
          <div className="notification-panel__title">
            <Bell size={24} />
            <h3>Уведомления</h3>
            {unreadCount > 0 && (
              <span className="notification-panel__unread-count">{unreadCount}</span>
            )}
          </div>
          <button
            className="notification-panel__close"
            onClick={onClose}
            aria-label="Закрыть панель уведомлений"
          >
            <X size={24} />
          </button>
        </div>

        <div className="notification-panel__content">
          {loading ? (
            <div className="notification-panel__loading">
              <p>Загрузка уведомлений...</p>
            </div>
          ) : error ? (
            <div className="notification-panel__error">
              <p>{error}</p>
            </div>
          ) : notifications.length === 0 ? (
            <div className="notification-panel__empty">
              <Bell size={48} className="notification-panel__empty-icon" />
              <p>Нет уведомлений</p>
            </div>
          ) : (
            <div className="notification-panel__list">
              {notifications.map((notification) => (
                <div
                  key={notification.id}
                  className={`notification-panel__item ${notification.is_read ? 'notification-panel__item--read' : 'notification-panel__item--unread'} notification-panel__item--${notification.type}`}
                  onClick={() => markAsRead(notification.id, notification.link)}
                  style={{ cursor: 'pointer' }}
                >
                  <div className="notification-panel__item-icon">
                    {getNotificationIcon(notification.type)}
                  </div>
                  <div className="notification-panel__item-content">
                    <h4 className="notification-panel__item-title">
                      {notification.title}
                      {notification.link && (
                        <span className="notification-panel__item-link" style={{ marginLeft: '6px', fontSize: '14px' }}>🔗</span>
                      )}
                    </h4>
                    <p className="notification-panel__item-message">{notification.message}</p>
                    <span className="notification-panel__item-time">{notification.time_ago}</span>
                  </div>
                  {!notification.is_read && (
                    <div className="notification-panel__unread-badge" />
                  )}
                </div>
              ))}
            </div>
          )}
        </div>

        {!loading && !error && notifications.length > 0 && unreadCount > 0 && (
          <div className="notification-panel__footer">
            <button
              className="notification-panel__action"
              onClick={markAllAsRead}
            >
              Отметить все как прочитанные
            </button>
          </div>
        )}
      </div>
    </>
  );
};

export default NotificationPanel;
