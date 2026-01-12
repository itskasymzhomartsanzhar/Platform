import React, { useState } from 'react';
import Lesson from '../components/Lesson/Lesson';
import Footer from '../components/Footer/Footer';
import { LanguageProvider } from "../contexts/LanguageContext";



const LessonPage = () => {
  return (
    <LanguageProvider>
      <Lesson />
      <Footer />
    </LanguageProvider>
  );
};

export default LessonPage;
