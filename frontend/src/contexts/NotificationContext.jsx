import React, { createContext, useContext } from 'react';
import { NotificationContainer, useNotification } from '../components/Notification/Notification';

const NotificationContext = createContext();

export const NotificationProvider = ({ children }) => {
  const notification = useNotification();
  
  return (
    <NotificationContext.Provider value={notification}>
      {children}
      <NotificationContainer 
        notifications={notification.notifications} 
        removeNotification={notification.removeNotification} 
      />
    </NotificationContext.Provider>
  );
};

export const useNotificationContext = () => {
  const context = useContext(NotificationContext);
  if (!context) {
    throw new Error('useNotificationContext must be used within NotificationProvider');
  }
  return context;
};

// Экспорт для удобного использования
export default NotificationContext;