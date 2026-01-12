import React, { useEffect, useState } from 'react';
import { Link, useParams, useNavigate } from 'react-router-dom';
import API from "../../utils/api";
import { useLanguage } from '../../contexts/LanguageContext';
import './Course.scss';
import {
  User,
  BookOpen,
  Clock,
  Sun,
  Moon,
  ArrowLeft
} from "lucide-react";

const Course = () => {
  const { t, currentLanguage } = useLanguage();
  const { id } = useParams();
  const courseId = Number(id);
  const navigate = useNavigate();

  const [course, setCourse] = useState(null);
  const [lessons, setLessons] = useState([]);
  const [lessonNumbers, setLessonNumbers] = useState([]);
  const [maxLesson, setMaxLesson] = useState(0);
  const [loading, setLoading] = useState(true);
  const [darkMode, setDarkMode] = useState(true);

  useEffect(() => {
    if (darkMode) {
      document.body.classList.add("dark");
    } else {
      document.body.classList.remove("dark");
    }
  }, [darkMode]);

  useEffect(() => {
    if (!courseId) return;
    setLoading(true);
    API.get(`courses/${courseId}/`)
      .then((res) => {
        setCourse(res.data);
      })
      .catch((err) => {
        console.error("Ошибка загрузки курса:", err);
      })
      .finally(() => setLoading(false));
  }, [courseId, currentLanguage]);

  useEffect(() => {
    if (!courseId) return;

    API.get(`lessons/?course=${courseId}`)
      .then((res) => {
        const lessonsData = res.data || [];
        const sortedLessons = lessonsData.sort((a, b) => a.number - b.number);
        setLessons(sortedLessons);
      })
      .catch((err) => {
        console.error("Ошибка загрузки уроков:", err);
        setLessons([]);
      });
  }, [courseId, currentLanguage]);

  useEffect(() => {
    if (!courseId) return;

    API.get("my-courses/")
      .then((res) => {
        const data = res.data || [];
        const myCourseObj = data.find((c) => c.course && Number(c.course.id) === courseId);

        if (!myCourseObj) {
          setLessonNumbers([]);
          setMaxLesson(0);
          return;
        }

        let raw = myCourseObj.lesson_numbers;
        let lessonsArr = [];

        if (Array.isArray(raw)) {
          lessonsArr = raw.map((n) => Number(n)).filter((n) => !Number.isNaN(n) && n > 0);
        } else if (typeof raw === "string" && raw.trim() !== "") {
          lessonsArr = raw
            .split(",")
            .map((s) => parseInt(s.trim(), 10))
            .filter((n) => !Number.isNaN(n) && n > 0);
        }

        lessonsArr = Array.from(new Set(lessonsArr)).sort((a, b) => a - b);
        setLessonNumbers(lessonsArr);
        setMaxLesson(lessonsArr.length ? Math.max(...lessonsArr) : 0);
      })
      .catch((err) => {
        console.error("Ошибка загрузки my-courses:", err);
        setLessonNumbers([]);
        setMaxLesson(0);
      });
  }, [courseId, currentLanguage]);

  const formatDuration = (seconds) => {
    if (!seconds) return `~ 5 ${t('course.minutes')}`;
    const minutes = Math.ceil(seconds / 60);
    return `~ ${minutes} ${t('course.minutes')}`;
  };

  if (loading || !course) {
    return (
      <div className="course-page__loading">
        <p>{t('course.loadingCourse')}</p>
      </div>
    );
  }

  const totalLessons = lessons.length || Number(course.lessons) || 0;
  const completedCount = lessonNumbers.length;
  const progressPercent = totalLessons > 0 ? Math.round((completedCount / totalLessons) * 100) : 0;

  return (
    <>
      <header className="course-page__header">
        <div className="course-page__header-container">
          <Link to="/">
            <button className="course-page__back-button">
              <ArrowLeft className="course-page__back-icon" size={20} />
              <span>{t('course.toHome')}</span>
            </button>
          </Link>
          <button 
            className="course-page__theme-toggle" 
            id="themeToggle" 
            aria-label={t('lesson.toggleTheme')}
            onClick={() => setDarkMode(!darkMode)}
          >
            {darkMode ? <Sun size={20} /> : <Moon size={20} />}
          </button>
        </div>
      </header>

      <main className="course-page__main">
        <div className="course-page__card">
          <div className="course-page__card-content">
            <img 
              src={course.photo} 
              alt={course.title} 
              className="course-page__thumbnail" 
            />
            <div className="course-page__info">
              <h1 className="course-page__title">{course.localized_title || course.title}</h1>
              <div className="course-page__meta">
                <div className="course-page__meta-item">
                  <User className="course-page__meta-icon" />
                  <span>{course.localized_speaker || course.speaker}</span>
                </div>
                <div className="course-page__meta-item">
                  <BookOpen className="course-page__meta-icon" />
                  <span>{totalLessons} {t('course.lessons')}</span>
                </div>
                <div className="course-page__meta-item">
                  <Clock className="course-page__meta-icon" />
                  <span>{course.time_length} {t('course.hours')}</span>
                </div>
              </div>
              <div className="course-page__progress">
                <div className="course-page__progress-header">
                  <span className="course-page__progress-title">{t('course.overallProgress')}</span>
                  <span className="course-page__progress-percent">{progressPercent}%</span>
                </div>
                <div className="course-page__progress-bar">
                  <div 
                    className="course-page__progress-fill" 
                    style={{ width: `${progressPercent}%` }}
                  ></div>
                </div>
                <p className="course-page__progress-text">
                  {t('course.lessonsCompleted', {
                    completed: completedCount,
                    total: totalLessons
                  })}
                </p>
              </div>
            </div>
          </div>
        </div>

        <h2 className="course-page__section-title">{t('course.courseContent')}</h2>
        
        <div className="course-page__lessons">
          {lessons.length > 0 ? (
            lessons.map((lesson) => {
              const lessonNum = lesson.number;
              const isCompleted = lessonNumbers.includes(lessonNum);
              const isAvailable = !isCompleted && lessonNum <= (maxLesson + 2);
              const isLocked = !isCompleted && !isAvailable;

              return (
                <div
                  key={lesson.id}
                  className={`course-page__lesson ${isCompleted ? "course-page__lesson--completed" : ""} ${isAvailable ? "course-page__lesson--available" : ""} ${isLocked ? "course-page__lesson--locked" : ""}`}
                >
                  <div className="course-page__lesson-icon">
                    {isCompleted ? (
                      <svg className="course-page__icon course-page__icon--fill" viewBox="0 0 24 24">
                        <polyline 
                          points="20 6 9 17 4 12" 
                          stroke="currentColor" 
                          fill="none" 
                          strokeWidth="2"
                        />
                      </svg>
                    ) : isAvailable ? (
                      <svg className="course-page__icon course-page__icon--fill" viewBox="0 0 24 24">
                        <circle 
                          cx="12" 
                          cy="12" 
                          r="10" 
                          fill="none" 
                          stroke="currentColor" 
                          strokeWidth="2"
                        />
                        <text 
                          x="12" 
                          y="16" 
                          textAnchor="middle" 
                          fontSize="12" 
                          fontWeight="bold" 
                          fill="currentColor"
                        >
                          {lessonNum}
                        </text>
                      </svg>
                    ) : (
                      <svg className="course-page__icon course-page__icon--fill" viewBox="0 0 24 24">
                        <polygon points="5 3 19 12 5 21 5 3" fill="currentColor" />
                      </svg>
                    )}
                  </div>

                  <div className="course-page__lesson-content">
                    <h3 className="course-page__lesson-title">{lesson.title}</h3>
                    <p className="course-page__lesson-duration">
                      {formatDuration(lesson.time_length)}
                    </p>
                  </div>

                  <div className="course-page__lesson-actions">
                    {isCompleted && (
                      <>
                        <button className="course-page__action-button course-page__action-button--success">
                          <svg className="course-page__icon course-page__icon--fill" viewBox="0 0 24 24">
                            <polyline 
                              points="20 6 9 17 4 12" 
                              stroke="currentColor" 
                              fill="none" 
                              strokeWidth="2"
                            />
                          </svg>
                          {t('course.completed')}
                        </button>
                        <Link to={`/lesson/${courseId}/${lessonNum}`}>
                          <button className="course-page__action-button course-page__action-button--secondary">
                            <svg className="course-page__icon course-page__icon--fill" viewBox="0 0 24 24">
                              <polygon points="5 3 19 12 5 21 5 3" fill="currentColor" />
                            </svg>
                            {t('course.rewatch')}
                          </button>
                        </Link>
                      </>
                    )}

                    {isAvailable && (
                      <Link to={`/lesson/${courseId}/${lessonNum}`}>
                        <button className="course-page__action-button course-page__action-button--primary">
                          <svg className="course-page__icon course-page__icon--fill" viewBox="0 0 24 24">
                            <polygon points="5 3 19 12 5 21 5 3" fill="currentColor" />
                          </svg>
                          {t('course.start')}
                        </button>
                      </Link>
                    )}
                  </div>
                </div>
              );
            })
          ) : (
            <div className="course-page__empty">
              <p>{t('course.noLessons')}</p>
            </div>
          )}
        </div>
      </main>
    </>
  );
};

export default Course;
