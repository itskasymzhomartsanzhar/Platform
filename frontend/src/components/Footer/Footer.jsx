import React from 'react';
import { 
  Crown, 
  Mail, 
  Phone, 
  MapPin, 
  Youtube,
  Heart,
  ArrowUp
} from 'lucide-react';
import { Link, useNavigate } from 'react-router-dom';
import { useLanguage } from '../../contexts/LanguageContext';
import './Footer.scss';

const Footer = () => {
  const { t } = useLanguage();
  const navigate = useNavigate();
  const telegramBotUrl = 'https://t.me/alberta_club_bot';
  
  const scrollToTop = () => {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const currentYear = new Date().getFullYear();

  const handleLogout = async () => {
    try {
      await fetch("/api/logout/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${localStorage.getItem("access")}`,
        },
        body: JSON.stringify({
          refresh: localStorage.getItem("refresh"),
        }),
      });
    } catch (error) {
      console.error("Ошибка выхода:", error);
    } finally {
      localStorage.removeItem("access");
      localStorage.removeItem("refresh");
      navigate("/login");
    }
  };

  return (
    <footer className="footer">
      <div className="footer-container">
        {/* Top Section */}
        <div className="footer-top">
          <div className="footer-grid">
            {/* Brand Section */}
            <div className="footer-section">
              <div className="footer-brand">
                <div className="footer-logo-wrapper">
                  <div className="footer-logo-glow"></div>
                  <div className="footer-logo">
                    <Crown className="footer-logo-icon" />
                  </div>
                </div>
                <span className="footer-brand-name">
                  {t('footer.brand')}
                </span>
              </div>
              <p className="footer-description">
                {t('footer.description')}
              </p>
              <div className="footer-social">
                <a 
                  href="https://www.youtube.com/@albertt" 
                  className="footer-social-link" 
                  aria-label="YouTube"
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  <Youtube size={20} />
                </a>
              </div>
            </div>

            {/* Navigation Links */}
            <div className="footer-section">
              <h3 className="footer-title">{t('footer.navigation')}</h3>
              <ul className="footer-links">
                <li>
                  <Link to="/" className="footer-link">
                    {t('nav.home')}
                  </Link>
                </li>
                <li>
                  <a
                    href={telegramBotUrl}
                    className="footer-link"
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    {t('footer.telegramBot')}
                  </a>
                </li>
                <li>
                  <Link to="/profile" className="footer-link">
                    {t('nav.profile')}
                  </Link>
                </li>
                <li>
                  <button className="footer-link footer-link--button" onClick={handleLogout}>
                    {t('common.logout')}
                  </button>
                </li>
              </ul>
            </div>

            {/* Support Links */}
            <div className="footer-section">
              <h3 className="footer-title">{t('footer.supportSection')}</h3>
              <ul className="footer-links">
                <li>
                  <Link to="/help" className="footer-link">
                    {t('footer.help')}
                  </Link>
                </li>
                <li>
                  <Link to="/terms" className="footer-link">
                    {t('footer.terms')}
                  </Link>
                </li>
                <li>
                  <Link to="/privacy" className="footer-link">
                    {t('footer.privacy')}
                  </Link>
                </li>
              </ul>
            </div>

            {/* Contact Section */}
            <div className="footer-section">
              <h3 className="footer-title">{t('footer.contacts')}</h3>
              <ul className="footer-contacts">
                <li className="footer-contact-item">
                  <Mail size={18} className="footer-contact-icon" />
                  <a 
                    href="mailto:info@alberta.club" 
                    className="footer-link"
                  >
                    info@alberta.club
                  </a>
                </li>
                <li className="footer-contact-item">
                  <Phone size={18} className="footer-contact-icon" />
                  <a 
                    href="tel:+79991234567" 
                    className="footer-link"
                  >
                    +7 (999) 123-45-67
                  </a>
                </li>
                <li className="footer-contact-item">
                  <MapPin size={18} className="footer-contact-icon" />
                  <span className="footer-contact-text">
                    {t('footer.location')}
                  </span>
                </li>
              </ul>
            </div>
          </div>
        </div>

        {/* Bottom Section */}
        <div className="footer-bottom">
          <div className="footer-bottom-content">
            <p className="footer-copyright">
              {t('footer.copyright', { year: currentYear })}
            </p>
            <p className="footer-love">
              {t('footer.madeWith')} <Heart size={16} className="footer-heart" /> {t('footer.forEducation')}
            </p>
          </div>
        </div>
      </div>

      {/* Scroll to Top Button */}
      <button 
        className="footer-scroll-top" 
        onClick={scrollToTop}
        aria-label={t('footer.scrollToTop')}
      >
        <ArrowUp size={20} />
      </button>
    </footer>
  );
};

export default Footer;
