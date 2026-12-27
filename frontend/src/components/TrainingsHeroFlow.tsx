"use client";

import { clsx } from "clsx";
import { useEffect, useMemo, useRef, useState } from "react";

import type { HeroSlide, TrainingDirection } from "@/lib/types";
import { heroCopySlides } from "@/lib/heroCopy";
import ActivityTabs from "./ActivityTabs";
import HeroSection from "./HeroSection";
import MobileTrainingIntro from "./MobileTrainingIntro";

const DESKTOP_MEDIA_QUERY = "(min-width: 1024px) and (min-height: 560px) and (prefers-reduced-motion: no-preference)";
const WHEEL_THRESHOLD = 24;
const TOUCH_THRESHOLD = 42;
const TRANSITION_LOCK_MS = 560;
const EXIT_DELAY_MS = 200;
const DIRECTIONS_HEADER_GAP = 52;
const FALLBACK_DIRECTIONS_TOP_OFFSET = 212;
const STANDARD_MODE_RESTORE_OFFSET = 52;

type PromoItem = {
  id: string | number;
  title: string;
  subtitle?: string;
  image?: string;
  href: string;
  label?: string;
  startDate?: string;
};

type TrainingsHeroFlowProps = {
  slides: HeroSlide[];
  clubName: string;
  tagline?: string;
  description?: string;
  promos?: PromoItem[];
  directions: TrainingDirection[];
  logoSrc?: string;
};

export default function TrainingsHeroFlow({
  slides,
  clubName,
  tagline,
  description,
  promos = [],
  directions,
  logoSrc,
}: TrainingsHeroFlowProps) {
  const introTexts = useMemo(() => heroCopySlides(description), [description]);
  const exitPhase = introTexts.length + 1;
  const tabsAnchorRef = useRef<HTMLDivElement | null>(null);
  const touchStartYRef = useRef<number | null>(null);
  const lockTimerRef = useRef<number | null>(null);
  const exitTimerRef = useRef<number | null>(null);
  const settleScrollTimerRef = useRef<number | null>(null);
  const [isDesktop, setIsDesktop] = useState(false);
  const [desktopScrollY, setDesktopScrollY] = useState(0);
  const [shouldUseIntro, setShouldUseIntro] = useState(false);
  const [introPhase, setIntroPhase] = useState(0);
  const [introCompleted, setIntroCompleted] = useState(false);
  const [directionsLandingScrollTop, setDirectionsLandingScrollTop] = useState<number | null>(null);
  const [shouldSnapToDirections, setShouldSnapToDirections] = useState(false);
  const [isTransitionLocked, setIsTransitionLocked] = useState(false);

  const introActive = isDesktop && shouldUseIntro && !introCompleted && introTexts.length > 0;
  const postIntroRestoreThreshold =
    directionsLandingScrollTop === null
      ? Number.POSITIVE_INFINITY
      : Math.max(directionsLandingScrollTop - STANDARD_MODE_RESTORE_OFFSET, 0);
  const postIntroLandingActive =
    isDesktop &&
    introCompleted &&
    directionsLandingScrollTop !== null &&
    (shouldSnapToDirections || desktopScrollY >= postIntroRestoreThreshold);
  const hideRotatingCopy = introActive || postIntroLandingActive;

  useEffect(() => {
    if (typeof window === "undefined") return;

    const media = window.matchMedia(DESKTOP_MEDIA_QUERY);
    const syncDesktop = () => {
      setIsDesktop(media.matches);
    };

    syncDesktop();
    setShouldUseIntro(media.matches && window.scrollY <= 8);
    media.addEventListener?.("change", syncDesktop);

    return () => {
      media.removeEventListener?.("change", syncDesktop);
    };
  }, []);

  useEffect(() => {
    return () => {
      if (lockTimerRef.current !== null) {
        window.clearTimeout(lockTimerRef.current);
      }
      if (exitTimerRef.current !== null) {
        window.clearTimeout(exitTimerRef.current);
      }
      if (settleScrollTimerRef.current !== null) {
        window.clearTimeout(settleScrollTimerRef.current);
      }
    };
  }, []);

  useEffect(() => {
    if (typeof window === "undefined") return;

    const syncScrollY = () => {
      setDesktopScrollY(window.scrollY);
    };

    syncScrollY();
    window.addEventListener("scroll", syncScrollY, { passive: true });
    window.addEventListener("resize", syncScrollY);

    return () => {
      window.removeEventListener("scroll", syncScrollY);
      window.removeEventListener("resize", syncScrollY);
    };
  }, []);

  useEffect(() => {
    if (!shouldSnapToDirections || typeof window === "undefined") return;

    const snapToDirections = () => {
      const targetScrollTop = getDirectionsTargetScrollTop();
      setDirectionsLandingScrollTop(targetScrollTop);
      window.scrollTo({ top: targetScrollTop, behavior: "auto" });
      settleScrollTimerRef.current = window.setTimeout(() => {
        window.scrollTo({ top: targetScrollTop, behavior: "auto" });
        settleScrollTimerRef.current = null;
      }, 140);
      setShouldSnapToDirections(false);
    };

    const rafId = window.requestAnimationFrame(snapToDirections);

    return () => {
      window.cancelAnimationFrame(rafId);
    };
  }, [directionsLandingScrollTop, shouldSnapToDirections]);

  useEffect(() => {
    if (!introActive || typeof document === "undefined") return;

    const previousHtmlOverflow = document.documentElement.style.overflow;
    const previousBodyOverflow = document.body.style.overflow;
    const previousBodyOverscroll = document.body.style.overscrollBehavior;

    document.documentElement.style.overflow = "hidden";
    document.body.style.overflow = "hidden";
    document.body.style.overscrollBehavior = "none";

    return () => {
      document.documentElement.style.overflow = previousHtmlOverflow;
      document.body.style.overflow = previousBodyOverflow;
      document.body.style.overscrollBehavior = previousBodyOverscroll;
    };
  }, [introActive]);

  const lockTransitions = () => {
    setIsTransitionLocked(true);
    if (lockTimerRef.current !== null) {
      window.clearTimeout(lockTimerRef.current);
    }
    lockTimerRef.current = window.setTimeout(() => {
      setIsTransitionLocked(false);
      lockTimerRef.current = null;
    }, TRANSITION_LOCK_MS);
  };

  const getDirectionsTargetScrollTop = () => {
    if (typeof window === "undefined") return 0;
    const tabsSection = tabsAnchorRef.current;
    if (!tabsSection) return 0;

    const heading = tabsSection.querySelector<HTMLElement>("[data-activity-tabs-heading]");
    const header = document.querySelector<HTMLElement>("[data-site-header]");
    const headerOffset = header
      ? header.getBoundingClientRect().height + DIRECTIONS_HEADER_GAP
      : FALLBACK_DIRECTIONS_TOP_OFFSET;
    const anchor = heading ?? tabsSection;
    const anchorTop = window.scrollY + anchor.getBoundingClientRect().top;

    return Math.max(anchorTop - headerOffset, 0);
  };

  const completeIntro = () => {
    lockTransitions();
    setIntroPhase(exitPhase);
    if (exitTimerRef.current !== null) {
      window.clearTimeout(exitTimerRef.current);
    }
    exitTimerRef.current = window.setTimeout(() => {
      setIntroCompleted(true);
      setIntroPhase(0);
      setDirectionsLandingScrollTop(null);
      setShouldSnapToDirections(true);
      exitTimerRef.current = null;
    }, EXIT_DELAY_MS);
  };

  const moveIntro = (direction: 1 | -1) => {
    if (!introActive || isTransitionLocked) return;

    if (direction < 0) {
      if (introPhase === 0) return;
      if (exitTimerRef.current !== null) {
        window.clearTimeout(exitTimerRef.current);
        exitTimerRef.current = null;
      }
      lockTransitions();
      setIntroPhase((current) => Math.max(current - 1, 0));
      return;
    }

    if (introPhase < introTexts.length) {
      lockTransitions();
      setIntroPhase((current) => current + 1);
      return;
    }

    completeIntro();
  };
  useEffect(() => {
    if (!introActive || typeof window === "undefined") return;

    const handleWheel = (event: WheelEvent) => {
      if (event.ctrlKey || event.defaultPrevented || document.querySelector('[role="dialog"]')) return;
      if (Math.abs(event.deltaY) < WHEEL_THRESHOLD) return;
      event.preventDefault();
      moveIntro(event.deltaY > 0 ? 1 : -1);
    };

    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.defaultPrevented || document.querySelector('[role="dialog"]')) return;
      if (event.target instanceof Element && event.target.closest("input, textarea, select, button, a, [contenteditable]")) return;
      if (["ArrowDown", "PageDown", " "].includes(event.key)) {
        event.preventDefault();
        moveIntro(1);
      }
      if (["ArrowUp", "PageUp"].includes(event.key)) {
        event.preventDefault();
        moveIntro(-1);
      }
    };

    const handleTouchStart = (event: TouchEvent) => {
      if (document.querySelector('[role="dialog"]')) return;
      touchStartYRef.current = event.touches[0]?.clientY ?? null;
    };

    const handleTouchEnd = (event: TouchEvent) => {
      const startY = touchStartYRef.current;
      const endY = event.changedTouches[0]?.clientY ?? null;
      touchStartYRef.current = null;
      if (startY === null || endY === null) return;
      const deltaY = startY - endY;
      if (Math.abs(deltaY) < TOUCH_THRESHOLD) return;
      moveIntro(deltaY > 0 ? 1 : -1);
    };

    window.addEventListener("wheel", handleWheel, { passive: false });
    window.addEventListener("keydown", handleKeyDown);
    window.addEventListener("touchstart", handleTouchStart, { passive: true });
    window.addEventListener("touchend", handleTouchEnd);

    return () => {
      window.removeEventListener("wheel", handleWheel);
      window.removeEventListener("keydown", handleKeyDown);
      window.removeEventListener("touchstart", handleTouchStart);
      window.removeEventListener("touchend", handleTouchEnd);
    };
  }, [introActive, introPhase, isTransitionLocked, introTexts.length]);

  return (
    <div className="space-y-20">
      <div
        className={clsx(
          "trainings-scroll-intro-shell",
          introActive && "is-intro-active",
        )}
      >
        <div
          className={clsx(
            "trainings-scroll-intro-stage",
            introActive && introPhase > 0 && "is-exiting",
          )}
        >
          <HeroSection
            slides={slides}
            clubName={clubName}
            tagline={tagline}
            copySlides={introTexts}
            promos={promos}
            hideRotatingCopy={hideRotatingCopy}
          />
        </div>

        <MobileTrainingIntro texts={introTexts} logoSrc={logoSrc} />

        {introActive && (
          <div className="trainings-scroll-intro-copy-layer" aria-live="polite">
            <div
              className={clsx(
                "trainings-scroll-intro-brand",
                introPhase > 0 && "is-visible",
              )}
            >
              {logoSrc ? (
                <img
                  src={logoSrc}
                  alt={`${clubName} logo`}
                  className="trainings-scroll-intro-brand-mark"
                />
              ) : (
                <div className="trainings-scroll-intro-brand-fallback" aria-hidden>
                  G
                </div>
              )}
            </div>

            {introTexts.map((text, index) => {
              const slidePhase = index + 1;
              const stateClassName =
                slidePhase === introPhase
                  ? "is-active"
                  : introPhase > slidePhase
                    ? "is-past"
                    : "is-future";

              return (
                <p
                  key={index}
                  aria-hidden={slidePhase !== introPhase}
                  className={clsx("trainings-scroll-intro-copy", stateClassName)}
                >
                  {text}
                </p>
              );
            })}
          </div>
        )}
      </div>

      <div
        ref={tabsAnchorRef}
        className={clsx(
          "transition-opacity duration-500",
          introActive && "lg:pointer-events-none lg:select-none lg:opacity-0",
        )}
        aria-hidden={introActive || undefined}
      >
        <ActivityTabs directions={directions} />
      </div>
    </div>
  );
}
