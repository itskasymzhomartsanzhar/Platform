import React, { useState } from 'react';
import Navbar from '../components/Navbar/Navbar';
import Statistics from '../components/Statistics/Statistics';
import Profile from '../components/Profile/Profile';
import Footer from '../components/Footer/Footer';
import { LanguageProvider } from "../contexts/LanguageContext";

const ProfilePage = ({ setAuth }) => {

  return (
    <LanguageProvider>
      <Navbar setAuth={setAuth} />
      <Statistics />
      <Profile />
      <Footer />
    </LanguageProvider>
  );
};

export default ProfilePage;
