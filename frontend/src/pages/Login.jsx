import React, { useState } from 'react';
import Login from '../components/Login/Login';


const LoginPage = ({ setAuth }) => {
  return (
    <Login setAuth={setAuth} />
  );
};


export default LoginPage;
