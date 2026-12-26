import { getSiteTexts } from "@/lib/api";
export const dynamic = 'force-dynamic';
export const revalidate = 0;

import CoachShowcase from "@/components/CoachShowcase";
import TrainingsHeroFlow from "@/components/TrainingsHeroFlow";
import LeadCtaButton from "@/components/LeadCtaButton";
import ScheduleExplorer from "@/components/ScheduleExplorer";
import {
  getArticles,
  getCamps,
  getClubProfile,
  getCoaches,
  getTrainingDirections,
  getTrainingMeta,
  resolveMediaUrl,
} from "@/lib/api";
// (animations handled inside client components)


export default async function TrainingsPage() {
  const [siteTexts, meta, directions, coaches, club, camps, articles] = await Promise.all([
    getSiteTexts(),
    getTrainingMeta(),
    getTrainingDirections(),
    getCoaches(),
    getClubProfile(),
    getCamps(new URLSearchParams("is_featured=1")),
    getArticles(new URLSearchParams("is_featured=1")),
  ]);

  const safeCoaches = Array.isArray(coaches) ? coaches : [];
  const safeCamps = Array.isArray(camps) ? camps : [];
  const safeArticles = Array.isArray(articles) ? articles : [];
  const featuredCoaches = safeCoaches.filter((coach) => coach.is_featured);
  if (process.env.NEXT_PUBLIC_DEBUG_MEDIA === "1") {
    for (const camp of safeCamps) {
      const raw = camp.hero_image || camp.header_image || null;
      const resolved = raw ? resolveMediaUrl(raw) ?? raw : null;
      console.log("[media] trainings hero promo camp", {
        slug: camp.slug,
        id: camp.id,
        raw,
        resolved,
      });
    }
    for (const article of safeArticles) {
      const raw = article.cover_image || null;
      const resolved = raw ? resolveMediaUrl(raw) ?? raw : null;
      console.log("[media] trainings hero promo article", {
        slug: article.slug,
        id: article.id,
        raw,
        resolved,
      });
    }
  }
  // form photo no longer used inline; hero background slideshow is controlled via env/club slides

  return (
    <div className="space-y-20 pb-10">
      <TrainingsHeroFlow
        directions={directions}
        logoSrc="/gabi-logo-mark.png"
        slides={club.hero_slides ?? []}
        clubName={club.name}
        tagline={"Тренировки\nВдохновение\nВовлеченность"}
        description={club.hero_description}
        promos={[
          ...([...safeCamps].sort(
            (a, b) => new Date(a.start_date).getTime() - new Date(b.start_date).getTime(),
          )).map((c) => ({
            id: `camp-${c.id}`,
            title: c.title,
            subtitle: `${new Date(c.start_date).toLocaleDateString("ru-RU", { day: "2-digit", month: "short" })} – ${new Date(c.end_date).toLocaleDateString("ru-RU", { day: "2-digit", month: "short" })}`,
            image: resolveMediaUrl(c.hero_image || c.header_image) ?? undefined,
            href: `/camps/${c.slug}`,
            startDate: c.start_date,
          })),
          ...safeArticles.slice(0, 3).map((a) => ({
            id: `article-${a.id}`,
            title: a.title,
            subtitle: a.excerpt,
            image: resolveMediaUrl(a.cover_image) ?? undefined,
            href: `/blog/${a.slug}`,
            label: 'Статья',
          })),
        ]}
      />

      <CoachShowcase coaches={featuredCoaches} intro={siteTexts["home.coaches_intro"]} />

      <ScheduleExplorer
        sessions={[]}
        directions={meta.directions}
        coaches={meta.coaches}
        locations={meta.locations}
        levels={meta.levels}
      />
      <section
        className="relative overflow-hidden rounded-[32px] bg-white shadow-[0_20px_60px_-25px_rgba(15,23,42,0.15)] border border-slate-200"
      >
        <div className="relative flex flex-col gap-6 px-8 py-14 md:flex-row md:items-center md:justify-between">
          <div className="max-w-xl space-y-3">
            <h3 className="text-3xl font-semibold uppercase tracking-[0.2em] text-gabi-dark">{siteTexts["home.cta_title"]}</h3>
            <p className="text-sm text-slate-600">
              {siteTexts["home.cta_body"]}
            </p>
          </div>
          <div className="flex flex-wrap gap-4">
            <a href="/pricing" className="btn-primary w-full sm:w-auto sm:min-w-[220px]">
              Смотреть тарифы
            </a>
            <a href="/camps" className="btn-primary w-full sm:w-auto sm:min-w-[220px]">
              Смотреть кэмпы
            </a>
            <LeadCtaButton
              label="Записаться сейчас"
              className="btn-secondary w-full sm:w-auto sm:min-w-[220px]"
              source="trainings-cta"
            />
            <a href="tel:+79309341395" className="btn-secondary w-full sm:w-auto sm:min-w-[220px]">
              Позвонить клубу
            </a>
          </div>
        </div>
      </section>
    </div>
  );
}
