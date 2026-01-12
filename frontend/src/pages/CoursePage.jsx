import React, { useState } from 'react';
import Course from '../components/Course/Course';

import Footer from '../components/Footer/Footer';
import { LanguageProvider } from "../contexts/LanguageContext";


const CoursePage = () => {
  return (
    <LanguageProvider>
      <Course />
      <Footer />
    </LanguageProvider>

  );
};

export default CoursePage;
