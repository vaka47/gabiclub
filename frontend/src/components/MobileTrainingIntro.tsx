"use client";

import { useEffect, useRef, useState } from "react";

const INTRO_KEY = "gabi:training-intro:v1";
const MOBILE = "(max-width: 1023px) and (min-height: 480px) and (prefers-reduced-motion: no-preference)";
const SLIDE_DURATION = 5000;

type Props = { texts: string[]; logoSrc?: string };

export default function MobileTrainingIntro({ texts, logoSrc }: Props) {
  const [index, setIndex] = useState<number | null>(null);
  const panel = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const media = window.matchMedia(MOBILE);
    if (!texts.length || !media.matches || window.scrollY > 8 || window.location.hash) return;
    if (document.activeElement && document.activeElement !== document.body) return;
    try {
      if (sessionStorage.getItem(INTRO_KEY)) return;
    } catch {
      // Visitors with disabled storage can still read the inline captions.
      return;
    }

    const frame = requestAnimationFrame(() => {
      if (window.scrollY > 8 || !media.matches) return;
      try {
        sessionStorage.setItem(INTRO_KEY, "shown");
      } catch {
        return;
      }
      setIndex(0);
    });
    return () => cancelAnimationFrame(frame);
  }, [texts.length]);

  const showing = index !== null;
  useEffect(() => {
    if (!showing) return;
    const media = window.matchMedia(MOBILE);
    const close = () => setIndex(null);
    const onScroll = () => { if (window.scrollY > 8) close(); };
    const onKey = (event: KeyboardEvent) => {
      if (["Escape", "Tab", "ArrowDown", "PageDown", " "].includes(event.key)) close();
    };
    const onOutside = (event: Event) => {
      if (!panel.current?.contains(event.target as Node)) close();
    };
    // With large system text, fall back to the full inline version if the panel would clip.
    const element = panel.current;
    const body = element?.querySelector(".mobile-training-intro-body");
    const skip = element?.querySelector("button");
    const observer = new ResizeObserver(() => {
      if (!body || !skip) return;
      const area = body.getBoundingClientRect();
      if (area.top < 106 || area.bottom > skip.getBoundingClientRect().top) close();
    });
    if (body) observer.observe(body);
    // Never capture the gesture. The same swipe continues through the page.
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("touchmove", close, { passive: true });
    window.addEventListener("wheel", close, { passive: true });
    window.addEventListener("keydown", onKey);
    window.addEventListener("pointerdown", onOutside);
    window.addEventListener("focusin", onOutside);
    window.addEventListener("pagehide", close);
    media.addEventListener("change", close);
    return () => {
      observer.disconnect();
      window.removeEventListener("scroll", onScroll);
      window.removeEventListener("touchmove", close);
      window.removeEventListener("wheel", close);
      window.removeEventListener("keydown", onKey);
      window.removeEventListener("pointerdown", onOutside);
      window.removeEventListener("focusin", onOutside);
      window.removeEventListener("pagehide", close);
      media.removeEventListener("change", close);
    };
  }, [showing]);

  useEffect(() => {
    if (index === null) return;
    const timer = window.setTimeout(
      () => setIndex(index + 1 < texts.length ? index + 1 : null),
      SLIDE_DURATION,
    );
    return () => window.clearTimeout(timer);
  }, [index, texts.length]);

  if (index === null) return null;
  return (
    <div className="mobile-training-intro" ref={panel}>
      <div className="mobile-training-intro-body">
        {logoSrc && <img src={logoSrc} alt="" className="mobile-training-intro-logo" />}
        <div className="mobile-training-intro-text" aria-hidden="true">
          {texts.map((text, i) => <p key={i} data-visible={index === i}>{text}</p>)}
        </div>
        <div className="mobile-training-intro-steps" aria-hidden="true">
          {texts.map((_, i) => (
            <span key={i} data-current={i === index} data-done={i < index}>
              <span style={{ animationDuration: SLIDE_DURATION + "ms" }} />
            </span>
          ))}
        </div>
      </div>
      <button type="button" className="mobile-training-intro-skip" onClick={() => setIndex(null)}>
        Пропустить
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor"
          strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
          <path d="M4 12h16m-6-6 6 6-6 6" />
        </svg>
      </button>
    </div>
  );
}
