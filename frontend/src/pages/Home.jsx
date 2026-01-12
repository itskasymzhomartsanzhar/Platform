import React, { useState } from 'react';
import Navbar from '../components/Navbar/Navbar';
import Statistics from '../components/Statistics/Statistics';
import MyCourse from '../components/MyCourse/MyCourse';
import Footer from '../components/Footer/Footer';
import { LanguageProvider } from "../contexts/LanguageContext";


const Home = ({ setAuth }) => {
  return (
    <LanguageProvider>
      <Navbar setAuth={setAuth} />
      <Statistics />
      <MyCourse />
      <Footer />
    </LanguageProvider>
  );
};

export default Home;
