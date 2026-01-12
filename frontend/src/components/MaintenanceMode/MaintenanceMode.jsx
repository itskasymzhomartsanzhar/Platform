import React, { useState, useEffect } from 'react';
import './MaintenanceMode.scss';
import { Wrench, AlertCircle } from 'lucide-react';
import API from '../../utils/api';

const MaintenanceMode = ({ children }) => {
  const [maintenanceData, setMaintenanceData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    checkMaintenanceStatus();

    const interval = setInterval(checkMaintenanceStatus, 60000);

    return () => clearInterval(interval);
  }, []);

  const checkMaintenanceStatus = async () => {
    try {
      const response = await API.get('maintenance-status/');
      setMaintenanceData(response.data);
      setLoading(false);
    } catch (error) {
      console.error('Error checking maintenance status:', error);
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="maintenance__loading">
        <div className="maintenance__spinner"></div>
      </div>
    );
  }

  if (maintenanceData?.is_enabled && !maintenanceData?.is_superuser) {
    return (
      <div className="maintenance">
        <div className="maintenance__container">
          <div className="maintenance__icon-wrapper">
            <Wrench size={80} className="maintenance__icon" />
          </div>

          <h1 className="maintenance__title">Технические работы</h1>
          <h2 className="maintenance__subtitle">Technical Maintenance</h2>

          <div className="maintenance__message">
            <p>{maintenanceData.message}</p>
          </div>

          <div className="maintenance__info">
            <AlertCircle size={20} />
            <p>Все ваши данные в безопасности и останутся на своих местах</p>
          </div>

          <div className="maintenance__footer">
            <div className="maintenance__dots">
              <div className="maintenance__dot"></div>
              <div className="maintenance__dot"></div>
              <div className="maintenance__dot"></div>
            </div>
            <p className="maintenance__check">Проверка статуса...</p>
          </div>
        </div>
      </div>
    );
  }

  return <>{children}</>;
};

export default MaintenanceMode;
