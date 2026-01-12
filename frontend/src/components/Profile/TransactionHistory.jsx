import React, { useState, useEffect } from 'react';
import './TransactionHistory.scss';
import { Clock, CheckCircle, XCircle, Loader, Calendar } from 'lucide-react';
import API from '../../utils/api';

const TransactionHistory = () => {
  const [transactions, setTransactions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchTransactions();
  }, []);

  const fetchTransactions = async () => {
    try {
      setLoading(true);
      setError('');
      const response = await API.get('payments/transactions/');
      const data = response.data?.results ?? response.data;
      setTransactions(data);
    } catch (err) {
      console.error('Error fetching transactions:', err);
      setError('Не удалось загрузить историю транзакций');
    } finally {
      setLoading(false);
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'success':
        return <CheckCircle size={24} className="status-icon success" />;
      case 'failed':
      case 'cancelled':
        return <XCircle size={24} className="status-icon failed" />;
      case 'pending':
      case 'processing':
        return <Clock size={24} className="status-icon pending" />;
      default:
        return <Clock size={24} className="status-icon" />;
    }
  };

  const getStatusClass = (status) => {
    switch (status) {
      case 'success':
        return 'success';
      case 'failed':
      case 'cancelled':
        return 'failed';
      case 'pending':
      case 'processing':
        return 'pending';
      default:
        return '';
    }
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return new Intl.DateTimeFormat('ru-RU', {
      day: '2-digit',
      month: 'long',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    }).format(date);
  };

  if (loading) {
    return (
      <div className="transaction-history">
        <h2>История транзакций</h2>
        <div className="transaction-loading">
          <Loader className="spinner" size={40} />
          <p>Загрузка транзакций...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="transaction-history">
        <h2>История транзакций</h2>
        <div className="transaction-error">
          <XCircle size={48} />
          <p>{error}</p>
          <button onClick={fetchTransactions} className="retry-button">
            Попробовать снова
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="transaction-history">
      <h2>История транзакций</h2>

      {transactions.length === 0 ? (
        <div className="transaction-empty">
          <Calendar size={64} className="empty-icon" />
          <p>У вас пока нет транзакций</p>
          <span>Купленные курсы будут отображаться здесь</span>
        </div>
      ) : (
        <div className="transaction-list">
          {transactions.map((transaction) => (
            <div key={transaction.id} className="transaction-item">
              <div className="transaction-main">
                {/* Иконка статуса */}

                {/* Информация о курсе */}
                <div className="transaction-info">

                  <div className="transaction-details">
                    <h3>{transaction.course_title}</h3>
                    <p className="transaction-method">
                      {transaction.payment_method_name || 'Способ оплаты не указан'}
                    </p>
                    <p className="transaction-date">
                      <Calendar size={14} />
                      {formatDate(transaction.created_at)}
                    </p>
                  </div>
                </div>

                {/* Сумма и статус */}
                <div className="transaction-summary">
                  <div className="transaction-amount">
                    -{transaction.amount} {transaction.currency === 'RUB' ? '₽' : transaction.currency}
                  </div>
                  <div className={`transaction-status ${getStatusClass(transaction.status)}`}>
                    {transaction.status_display}
                  </div>
                </div>
              </div>

              {/* Дополнительная информация для завершенных транзакций */}
              {transaction.completed_at && (
                <div className="transaction-completed">
                  <CheckCircle size={16} />
                  Завершено: {formatDate(transaction.completed_at)}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default TransactionHistory;
