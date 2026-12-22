import React, { useEffect, useState } from "react";
import "./HomeCarousel.css";

import banner1 from "../assets/home/banner1.png";
import banner2 from "../assets/home/banner2.png";
import banner3 from "../assets/home/banner3.png";

const images = [banner1, banner2, banner3];

const HomeCarousel = () => {
  const [index, setIndex] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => {
      setIndex((prev) => (prev + 1) % images.length);
    }, 5000);
    return () => clearInterval(timer);
  }, []);

  return (
    <div className="carousel-container">
      <div className="carousel-wrapper">
        {images.map((img, i) => (
          <img
            key={i}
            src={img}
            alt={`Banner ${i + 1}`}
            className={`carousel-image ${i === index ? "active" : ""}`}
          />
        ))}
      </div>

      <button
        className="carousel-btn left"
        onClick={() =>
          setIndex((i) => (i === 0 ? images.length - 1 : i - 1))
        }
      >
        ❮
      </button>

      <button
        className="carousel-btn right"
        onClick={() =>
          setIndex((i) => (i + 1) % images.length)
        }
      >
        ❯
      </button>

      <div className="carousel-dots">
        {images.map((_, i) => (
          <span
            key={i}
            className={`dot ${i === index ? "active" : ""}`}
            onClick={() => setIndex(i)}
          />
        ))}
      </div>
    </div>
  );
};

export default HomeCarousel;
