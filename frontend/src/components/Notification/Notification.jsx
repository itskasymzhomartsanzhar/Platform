import React, { useState, useEffect } from 'react';
import { X, CheckCircle, AlertCircle, Info, AlertTriangle } from 'lucide-react';
import './Notification.scss';

const Notification = ({
  message,
  type = 'info',
  duration = 5000,
  onClose
}) => {
  const [isVisible, setIsVisible] = useState(true);
  const [isExiting, setIsExiting] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => {
      handleClose();
    }, duration);

    return () => clearTimeout(timer);
  }, [duration]);

  const handleClose = () => {
    setIsExiting(true);
    setTimeout(() => {
      setIsVisible(false);
      if (onClose) onClose();
    }, 300);
  };

  const getIcon = () => {
    switch (type) {
      case 'success':
        return <CheckCircle className="notification__icon" />;
      case 'error':
        return <AlertCircle className="notification__icon" />;
      case 'warning':
        return <AlertTriangle className="notification__icon" />;
      default:
        return <Info className="notification__icon" />;
    }
  };

  if (!isVisible) return null;

  return (
    <div className={`notification notification--${type} ${isExiting ? 'notification--exit' : ''}`}>
      <div className="notification__content">
        <div className={`notification__icon-wrapper notification__icon-wrapper--${type}`}>
          {getIcon()}
        </div>
        <p className="notification__message">{message}</p>
      </div>
      <button 
        className="notification__close"
        onClick={handleClose}
        aria-label="Закрыть уведомление"
      >
        <X size={16} />
      </button>
      <div className={`notification__progress notification__progress--${type}`} style={{ animationDuration: `${duration}ms` }} />
    </div>
  );
};

export const NotificationContainer = ({ notifications, removeNotification }) => {
  return (
    <div className="notification-stack">
      {notifications.map((notification) => (
        <Notification
          key={notification.id}
          message={notification.message}
          type={notification.type}
          duration={notification.duration}
          onClose={() => removeNotification(notification.id)}
        />
      ))}
    </div>
  );
};

export const useNotification = () => {
  const [notifications, setNotifications] = useState([]);

  const addNotification = (message, type = 'info', duration = 5000) => {
    const id = Date.now() + Math.random();
    const newNotification = { id, message, type, duration };
    setNotifications((prev) => [...prev, newNotification]);
  };

  const removeNotification = (id) => {
    setNotifications((prev) => prev.filter((notification) => notification.id !== id));
  };

  return { notifications, addNotification, removeNotification };
};

export default Notification;
