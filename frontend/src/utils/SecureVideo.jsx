import React, { useEffect, useRef, useState } from "react";
import videojs from "video.js";
import "video.js/dist/video-js.scss";
import "./SecureVideo.scss";

export default function SecureVideo({ apiBase, videoId }) {
  const videoRef = useRef(null);
  const playerRef = useRef(null);
  const [wmText, setWmText] = useState("");

  useEffect(() => {
    async function init() {
      // Запросим у бэкенда данные для воспроизведения
      const res = await fetch(`${apiBase}/api/videos/${videoId}/play`, { credentials: "include" });
      if (!res.ok) {
        console.error("No access or server error");
        return;
      }
      const json = await res.json();
      setWmText(json.watermark_text || "");

      // если используем прокси — строим proxied playlist url
      const playlistUrl = json.use_proxy ? `${apiBase}${json.stream_proxy}` : json.playback_url;

      const options = {
        autoplay: false,
        controls: true,
        fluid: true,
        sources: [{ src: playlistUrl, type: "application/x-mpegURL" }],
      };

      const player = videojs(videoRef.current, options);
      playerRef.current = player;

      // блокируем контекстное меню
      const el = player.el();
      el.addEventListener("contextmenu", (e) => e.preventDefault());

      player.on("play", () => {
        // логируем событие (опционально)
        navigator.sendBeacon(`${apiBase}/api/logs/play`, JSON.stringify({ videoId }));
      });
    }

    init();

    return () => {
      if (playerRef.current) {
        playerRef.current.dispose();
      }
    };
  }, [apiBase, videoId]);

  return (
    <div className="secure-video-wrap">
      <div className="video-container">
        <div data-vjs-player>
          <video ref={videoRef} className="video-js vjs-big-play-centered" />
        </div>

        <div className="wm-overlay" aria-hidden="true">
          <div className="wm-tiles">
            {Array.from({ length: 9 }).map((_, i) => (
              <div key={i} className="wm-item">{wmText}</div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
