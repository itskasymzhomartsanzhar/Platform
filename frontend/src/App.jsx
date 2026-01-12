import React, { useState, useEffect } from "react";
import { Routes, Route, useLocation, Navigate, useNavigate } from 'react-router-dom';
import Home from './pages/Home';
import LoginPage from './pages/Login';
import ResetPasswordPage from './pages/ResetPassword';
import ProfilePage from './pages/ProfilePage';
import CoursePage from './pages/CoursePage';
import LessonPage from './pages/LessonPage';
import MaintenanceMode from './components/MaintenanceMode/MaintenanceMode';


const App = () => {
  const [auth, setAuth] = useState(!!localStorage.getItem("access"));
  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    if (!auth && location.pathname !== "/login") {
      navigate("/login", { replace: true });
    }
  }, [auth, location, navigate]);

  return (
    <MaintenanceMode>
      <Routes>
        {!auth ? (
          <>
            <Route path="/login" element={<LoginPage setAuth={setAuth} />} />
            <Route path="/reset-password" element={<ResetPasswordPage />} />
            <Route path="*" element={<Navigate to="/login" replace />} />
          </>
        ) : (
          <>
            <Route path="/" element={<Home setAuth={setAuth} />} />
            <Route path="/course" element={<CoursePage />} />
            <Route path="/course/:id" element={<CoursePage />} />
            <Route path="/profile" element={<ProfilePage setAuth={setAuth} />} />
            <Route path="/lesson" element={<LessonPage />} />
            <Route path="/lesson/:courseId/:lessonNumber" element={<LessonPage />} />

            <Route path="*" element={<Navigate to="/" replace />} />
          </>
        )}
      </Routes>
    </MaintenanceMode>
  );
};

export default App;
