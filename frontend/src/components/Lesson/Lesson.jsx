import React, { useEffect, useState } from "react";
import { Link, useParams, useNavigate } from 'react-router-dom';
import API from "../../utils/api";
import { useLanguage } from '../../contexts/LanguageContext';
import "./Lesson.scss";
import {
  User,
  Clock,
  BookOpen,
  Download,
  Sun,
  Moon,
  ArrowLeft
} from "lucide-react";

const Lesson = () => {
  const { t, currentLanguage } = useLanguage();
  const { courseId, lessonNumber } = useParams();
  const navigate = useNavigate();

  const [lesson, setLesson] = useState(null);
  const [totalLessons, setTotalLessons] = useState(0);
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
    if (!courseId || !lessonNumber) return;
    setLoading(true);

    API.get(`lessons/?course=${courseId}`)
      .then((res) => {
        if (Array.isArray(res.data) && res.data.length > 0) {
          setTotalLessons(res.data.length);
          const currentLesson = res.data.find(
            (l) => Number(l.number) === Number(lessonNumber)
          );
          setLesson(currentLesson || null);
        } else {
          console.warn("Уроки не найдены");
        }
      })
      .catch((err) => {
        console.error("Ошибка загрузки урока:", err);
      })
      .finally(() => setLoading(false));
  }, [courseId, lessonNumber, currentLanguage]);

  if (loading) return <p>{t('common.loading')}</p>;
  if (!lesson) return <p>{t('lesson.lessonNotFound')}</p>;

  const { title, description, knowledge, time_length, course, video_code, video_file } = lesson;

  const displayTitle = lesson.localized_title || title;
  const displayDescription = lesson.localized_description || description;
  const displayKnowledge = lesson.localized_knowledge || knowledge;
  const displayVideoCode = lesson.localized_video_code || video_code;
  const displayVideoFile = lesson.localized_video_file || video_file;

  const knowledgeList =
    displayKnowledge?.split(/\r?\n|[0-9]+\.\s+/).filter((s) => s.trim() !== "") || [];

  const date = new Date(course?.created_at);
  const formattedDate = date.toLocaleDateString("ru-RU", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });

  const current = Number(lessonNumber);
  const progressPercent = Math.min(
    Math.round((current / totalLessons) * 100),
    100
  );

  return (
    <>
      <header className="lesson-page__header">
        <div className="lesson-page__header-container">
          <Link to={`/course/${courseId}`}>
            <button className="lesson-page__back-button">
              <ArrowLeft className="lesson-page__back-icon" size={20} />
              <span>{t('lesson.backToCourse')}</span>
            </button>
          </Link>
          <button 
            className="lesson-page__theme-toggle" 
            id="themeToggle" 
            aria-label={t('lesson.toggleTheme')}
            onClick={() => setDarkMode(!darkMode)}
          >
            {darkMode ? <Sun size={20} /> : <Moon size={20} />}
          </button>
        </div>
      </header>

      <main className="lesson-page__main">
        <div className="lesson-page__video-card">
          <div className="lesson-page__video-wrapper">
            <div
              style={{ position: "relative", paddingTop: "53.13%", width: "100%" }}
            >
              <iframe
                src={
                  displayVideoCode
                    ? `https://kinescope.io/embed/${displayVideoCode}`
                    : displayVideoFile || ""
                }
                allow="autoplay; fullscreen; picture-in-picture; encrypted-media; gyroscope; accelerometer; clipboard-write; screen-wake-lock;"
                frameBorder="0"
                allowFullScreen
                style={{
                  position: "absolute",
                  width: "100%",
                  height: "100%",
                  top: 0,
                  left: 0,
                }}
                title="Видео урока"
              />
            </div>
          </div>
          
          <div className="lesson-page__header-card">
            <div className="lesson-page__info">
              <h1 className="lesson-page__title">{displayTitle}</h1>
              <div className="lesson-page__meta">
                <div className="lesson-page__meta-item">
                  <User className="lesson-page__meta-icon" />
                  {course?.localized_speaker || course?.speaker || t('lesson.unknownAuthor')}
                </div>
                <div className="lesson-page__meta-item">
                  <BookOpen className="lesson-page__meta-icon" />
                  {time_length || 0} {t('lesson.minutes')}
                </div>
                <div className="lesson-page__meta-item">
                  <Clock className="lesson-page__meta-icon" />
                  {t('lesson.added')} {formattedDate}
                </div>
              </div>
            </div>
          </div>
        </div>

        <div className="lesson-page__content">
          <div className="lesson-page__card">
            <h2 className="lesson-page__card-title">
              <svg viewBox="0 0 24 24">
                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                <polyline points="14 2 14 8 20 8"></polyline>
                <line x1="16" y1="13" x2="8" y2="13"></line>
                <line x1="16" y1="17" x2="8" y2="17"></line>
              </svg>
              {t('lesson.description')}
            </h2>
            <div className="lesson-page__material">
              <p className="lesson-page__text">{displayDescription}</p>
              
              {knowledgeList.length > 0 && (
                <>
                  <h3>{t('lesson.whatYouLearn')}:</h3>
                  {knowledgeList.map((item, idx) => (
                    <p key={idx}>{idx + 1}. {item}</p>
                  ))}
                </>
              )}
            </div>
          </div>

          {lesson.materials && lesson.materials.length > 0 && (
            <div className="lesson-page__card">
              <h2 className="lesson-page__card-title">
                <svg viewBox="0 0 24 24">
                  <path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"></path>
                  <polyline points="13 2 13 9 20 9"></polyline>
                </svg>
                {t('lesson.lessonFiles')}
              </h2>
              {lesson.materials.map((material) => (
                <a 
                  key={material.id} 
                  href={material.file} 
                  target="_blank" 
                  rel="noopener noreferrer" 
                  className="lesson-page__material-item" 
                  download
                >
                  <div className="lesson-page__material-info">
                    <div className="lesson-page__material-icon">
                      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                        <polyline points="14 2 14 8 20 8"></polyline>
                      </svg>
                    </div>
                    <span className="lesson-page__material-name">
                      {material.title || t('lesson.material')}
                    </span>
                  </div>
                  <Download className="lesson-page__material-download" />
                </a>
              ))}
            </div>
          )}
        </div>

        <div className="lesson-page__progress">
          <div className="lesson-page__progress-header">
            <div className="lesson-page__progress-label">
              <svg viewBox="0 0 24 24">
                <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>
              </svg>
              {t('lesson.courseProgress')}
            </div>
            <div className="lesson-page__progress-percent">{progressPercent}%</div>
          </div>
          <div className="lesson-page__progress-bar">
            <div className="lesson-page__progress-fill" style={{ width: `${progressPercent}%` }}></div>
          </div>
          <p className="lesson-page__progress-text">
            {t('lesson.lessonsPassed', { current, total: totalLessons })}
          </p>
        </div>

        <div className="lesson-page__nav">
          <button
            className={`lesson-page__nav-button lesson-page__nav-button--prev ${current <= 1 ? "lesson-page__nav-button--hidden" : ""}`}
            onClick={() =>
              current > 1 && navigate(`/lesson/${courseId}/${current - 1}`)
            }
          >
            <svg className="lesson-page__icon" viewBox="0 0 24 24">
              <line x1="19" y1="12" x2="5" y2="12"></line>
              <polyline points="12 19 5 12 12 5"></polyline>
            </svg>
            {t('lesson.previousLesson')}
          </button>

          {current < totalLessons && (
            <button
              className="lesson-page__nav-button lesson-page__nav-button--next"
              onClick={() => navigate(`/lesson/${courseId}/${current + 1}`)}
            >
              {t('lesson.nextLesson')}
              <svg className="lesson-page__icon" viewBox="0 0 24 24">
                <line x1="5" y1="12" x2="19" y2="12"></line>
                <polyline points="12 5 19 12 12 19"></polyline>
              </svg>
            </button>
          )}
        </div>
      </main>
    </>
  );
};

export default Lesson;
