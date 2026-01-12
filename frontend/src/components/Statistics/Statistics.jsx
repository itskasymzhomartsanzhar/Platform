import React, { useEffect, useState } from "react";
import './Statistics.scss';
import { Trophy, Award, Gift } from "lucide-react";
import API from "../../utils/api";
import { useLanguage } from '../../contexts/LanguageContext';

const Statistics = () => {
    const [user, setUser] = useState(null);
    const { t } = useLanguage();
    useEffect(() => {
      API.get("me/")
        .then((res) => setUser(res.data))
        .catch(() => setUser(null));
    }, []);

    if (!user) return <p>Загрузка...</p>;

    const formatDate = (isoString) => {
        const date = new Date(isoString);
        const options = { day: "numeric", month: "long", year: "numeric" };
        return date.toLocaleDateString("ru-RU", options);
    };

    return (
            <div className="stats container">
            <div className="stats__header">
                <div>
                    <h1 className="stats__title">{t('common.welcome', { name: user.first_name })}! <span className="stats__wave">👋</span></h1>
                    <p className="stats__subtitle">{t('home.memberSince', { date:formatDate(user.date_joined) })}</p>
                </div>
            </div>

            <div className="stats__grid">
                <div className="stats__card">
                    <div className="stats__icon stats__icon--blue">
                        <Trophy className="stats__icon-svg" />

                    </div>
                    <div>
                        <div className="stats__value">#3</div>
                        <div className="stats__label">{t('home.rating')}</div>
                    </div>
                    <div className="stats__overlay stats__overlay--blue"></div>
                </div>

                <div className="stats__card">
                    <div className="stats__icon stats__icon--orange">
                        <Gift className="stats__icon-svg" />
                    </div>
                    <div>
                        <div className="stats__value">1250</div>
                        <div className="stats__label">{t('home.points')}</div>
                    </div>
                    <div className="stats__overlay stats__overlay--orange"></div>
                </div>

                <div className="stats__card">
                    <div className="stats__icon stats__icon--yellow">
                      <Award className="stats__icon-svg" />
                    </div>
                    <div>
                        <div className="stats__value">{user.rewards ? user.rewards : 0}</div>
                        <div className="stats__label">{t('home.rewards')}</div>
                    </div>
                    <div className="stats__overlay stats__overlay--yellow"></div>
                </div>
            </div>
        </div>
  );
};

export default Statistics;
