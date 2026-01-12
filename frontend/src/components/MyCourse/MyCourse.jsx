import React, { useEffect, useState } from "react";
import './MyCourse.scss';
import { ChevronRight, Lock } from "lucide-react";
import { Link, useNavigate } from 'react-router-dom';
import API from "../../utils/api";
import { useLanguage } from '../../contexts/LanguageContext';
import PaymentModal from '../Payment/PaymentModal';

const MyCourse = () => {
  const [myCourses, setMyCourses] = useState([]);
  const [allCourses, setAllCourses] = useState([]);
  const [lockedCourses, setLockedCourses] = useState([]);
  const [selectedCourse, setSelectedCourse] = useState(null);
  const [isPaymentModalOpen, setIsPaymentModalOpen] = useState(false);
  const { t, currentLanguage } = useLanguage();
  const navigate = useNavigate();

  useEffect(() => {
    // Загружаем мои курсы
    API.get("my-courses/")
      .then((res) => {
        setMyCourses(res.data);
      })
      .catch((err) => {
        console.error("Ошибка загрузки моих курсов:", err);
      });

    // Загружаем все курсы
    API.get("courses/")
      .then((res) => {
        setAllCourses(res.data);
      })
      .catch((err) => {
        console.error("Ошибка загрузки всех курсов:", err);
      });
  }, [currentLanguage]);

  // Определяем недоступные курсы
  useEffect(() => {
    if (myCourses.length > 0 && allCourses.length > 0) {
      const myCourseIds = myCourses.map(uc => uc.course.id);
      const locked = allCourses.filter(course => !myCourseIds.includes(course.id));
      setLockedCourses(locked);
    } else if (allCourses.length > 0) {
      setLockedCourses(allCourses);
    }
  }, [myCourses, allCourses]);

  // Функция для правильного склонения слова "курс"
  const getCoursesCountText = (count) => {
    if (count === 1) {
      return `${count} ${t('course.course')}`;
    } else if (count >= 2 && count <= 4) {
      return t('course.coursesCount', { count });
    } else {
      return t('course.coursesCountMany', { count });
    }
  };

  const handleOpenPaymentModal = (course) => {
    setSelectedCourse(course);
    setIsPaymentModalOpen(true);
  };

  const handleClosePaymentModal = () => {
    setIsPaymentModalOpen(false);
    setSelectedCourse(null);
  };

  const handleStartFreeCourse = async (course) => {
    try {
      await API.post("courses/enroll-free/", { course_id: course.id });
      navigate(`/course/${course.id}`);
    } catch (err) {
      console.error("Ошибка выдачи бесплатного курса:", err);
    }
  };

  const isRussian = currentLanguage?.language_code === 'RU';
  const priceCurrencySymbol = isRussian ? '₽' : '$';

  return (
    <>
      <div className="courses-header container">
        <h2 className="courses-title">{t('course.yourCourses')}</h2>
        <span className="courses-count">{getCoursesCountText(myCourses.length)}</span>
      </div>

      <div className="courses-grid container">
        {myCourses.length > 0 ? (
          myCourses.map((userCourse) => (
            <Link 
              to={`/course/${userCourse.course.id}`} 
              key={userCourse.id}
            >
              <div className="course-card-owned">
                <div className="course-card">
                  <div className="course-gradient blue"></div>
                  <div className="course-content">
                    <div className="course-header">
                      <div className="course-info">
                        <img
                          src={userCourse.course.photo}
                          alt={userCourse.course.localized_title || userCourse.course.title}
                          className="instructor-avatar"
                        />
                        <div>
                          <h3 className="course-title">
                            {userCourse.course.localized_title || userCourse.course.title}
                          </h3>
                          <p className="course-lessons">
                            {userCourse.course.lessons} {t('course.lessons')}
                          </p>
                        </div>
                      </div>
                      <div className="play-button blue">
                        <svg className="icon icon-fill" viewBox="0 0 24 24">
                          <polygon points="5 3 19 12 5 21 5 3"></polygon>
                        </svg>
                      </div>
                    </div>

                    <div className="progress-section">
                      <div className="progress-header">
                        <span className="progress-label">
                          {t('course.progress')}
                        </span>
                        <span className="progress-percentage">
                          {Math.round(userCourse.progress)}%
                        </span>
                      </div>
                      <div className="progress-bar-container">
                        <div 
                          className="progress-bar blue" 
                          style={{ width: `${userCourse.progress}%` }}
                        ></div>
                      </div>
                      <p className="progress-text">
                        {t('course.lessonsCompleted', {
                          completed: userCourse.lessons_completed,
                          total: userCourse.course.lessons
                        })}
                      </p>
                    </div>

                    <button className="continue-button blue">
                      <span>{t('course.continueLesson')}</span>
                      <svg className="icon" viewBox="0 0 24 24">
                        <line x1="5" y1="12" x2="19" y2="12"></line>
                        <polyline points="12 5 19 12 12 19"></polyline>
                      </svg>
                    </button>
                  </div>
                </div>
              </div>
            </Link>
          ))
        ) : (
          <div className="no-courses">
            <p>{t('course.noCourses')}</p>
          </div>
        )}
      </div>

      {/* Другие курсы (заблокированные) */}
      {lockedCourses.length > 0 && (
        <>
          <div className="courses-header container" style={{ marginTop: '3rem' }}>
            <h2 className="courses-title">{t('course.anotherCourses')}</h2>
            <span className="courses-count">{getCoursesCountText(lockedCourses.length)}</span>
          </div>

          <div className="courses-grid container">
            {lockedCourses.map((course) => {
              const isFree = course.price === 0;
              return (
              <div
                key={course.id}
                className="course-card-owned"
                onClick={() => (isFree ? handleStartFreeCourse(course) : handleOpenPaymentModal(course))}
                style={{ cursor: 'pointer' }}
              >
                <div className="course-card locked-course">
                  <div className="course-gradient blue"></div>
                  <div className="course-content">
                    <div className="course-header">
                      <div className="course-info">
                        <img
                          src={course.photo}
                          alt={course.localized_title || course.title}
                          className="instructor-avatar"
                        />
                        <div>
                          <h3 className="course-title">
                            {course.localized_title || course.title}
                          </h3>
                          <p className="course-lessons">
                            {course.lessons} {t('course.lessons')}
                          </p>
                        </div>
                      </div>
                      {!isFree && (
                        <div className="play-button locked">
                          <Lock size={24} />
                        </div>
                      )}
                    </div>

                    <div className="locked-info">
                      <div className="price-info">
                        <span className="price-label">{t('course.price')}:</span>
                        <span className="price-value">{course.price} {priceCurrencySymbol}</span>
                      </div>
                      {isFree ? (
                        <p className="locked-text">
                          {t('course.freeCourseMessage')}
                        </p>
                      ) : (
                        <p className="locked-text">
                          <Lock size={16} />
                          {t('course.courseLockedMessage')}
                        </p>
                      )}
                    </div>

                    <button className="continue-button locked">
                      <span>{isFree ? t('course.start') : t('course.buyAccess')}</span>
                      <svg className="icon" viewBox="0 0 24 24">
                        <line x1="5" y1="12" x2="19" y2="12"></line>
                        <polyline points="12 5 19 12 12 19"></polyline>
                      </svg>
                    </button>
                  </div>
                </div>
              </div>
              );
            })}
          </div>
        </>
      )}

      {/* Модальное окно оплаты */}
      {selectedCourse && (
        <PaymentModal
          isOpen={isPaymentModalOpen}
          onClose={handleClosePaymentModal}
          course={selectedCourse}
        />
      )}
    </>
  );
};

export default MyCourse;
