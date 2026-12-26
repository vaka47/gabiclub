import { getSiteTexts } from "@/lib/api";
export const dynamic = "force-dynamic";
export const revalidate = 0;

import DebugImage from "@/components/DebugImage";
import Link from "next/link";
import { format } from "date-fns";
import { ru } from "date-fns/locale";

import LeadCtaButton from "@/components/LeadCtaButton";
import { resolveMediaUrl } from "@/lib/api";
import { getCamps } from "@/lib/api";
import type { Camp } from "@/lib/types";

function formatCampDates(camp: Camp) {
  const start = format(new Date(camp.start_date), "d MMM", { locale: ru });
  const end = format(new Date(camp.end_date), "d MMM", { locale: ru });
  return `${start} — ${end}`;
}

function CampCard({ camp, archived = false }: { camp: Camp; archived?: boolean }) {
  const price = Number(camp.price_from);
  const preferred = camp.header_image || camp.hero_image;
  const img = preferred ? (resolveMediaUrl(preferred) ?? preferred) : null;
  if (process.env.NEXT_PUBLIC_DEBUG_MEDIA === '1') {
    console.log('[media] camp card hero', { slug: camp.slug, raw: preferred, resolved: img });
  }
  return (
    <article className="card-surface flex h-full flex-col overflow-hidden">
      <Link href={`/camps/${camp.slug}`} className="relative block h-52 w-full overflow-hidden rounded-2xl" aria-label={`Открыть страницу кэмпа ${camp.title}`}>
        {img ? (
          <DebugImage debugName={`camp-card:${camp.slug}`} src={img} alt={camp.title} fill className="object-cover" />
        ) : (
          <div className="flex h-full items-center justify-center bg-gabi-blue/20 text-lg font-semibold text-gabi-blue">
            {camp.location}
          </div>
        )}
        <span className="absolute left-4 top-4 rounded-full bg-white/90 px-3 py-1 text-xs font-semibold uppercase tracking-wide text-gabi-blue">
          {archived && camp.status !== "completed" ? "Архив" : camp.status_display ?? camp.status}
        </span>
      </Link>
      <div className="mt-6 flex flex-col gap-4">
        <div>
          <Link
            href={`/camps/${camp.slug}`}
            className="inline-flex items-center gap-2"
            aria-label={`Открыть страницу кэмпа ${camp.title}`}
          >
            <h3 className="text-xl font-semibold text-gabi-dark transition-colors hover:text-gabi-blue">
              {camp.title}
            </h3>
          </Link>
          <p className="text-sm text-slate-500">{camp.summary}</p>
        </div>
        <div className="flex flex-wrap items-center gap-3 text-sm text-slate-500">
          <span className="rounded-full bg-slate-100 px-3 py-1 text-gabi-blue">{formatCampDates(camp)}</span>
          <span>{camp.location}</span>
        </div>
        <div className="flex items-center justify-between text-sm text-gabi-dark">
          <span className="text-lg font-semibold text-gabi-blue">{price > 0 ? `от ${price.toLocaleString("ru-RU")} ₽` : "Цена по запросу"}</span>
          <Link href={`/camps/${camp.slug}`} className="btn-secondary">
            Подробнее
          </Link>
        </div>
      </div>
    </article>
  );
}

export default async function CampsPage() {
  const [camps, siteTexts] = await Promise.all([getCamps(), getSiteTexts()]);
  const today = new Intl.DateTimeFormat("sv-SE", {
    timeZone: "Europe/Moscow",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).format(new Date());
  const isArchived = (camp: Camp) =>
    camp.status === "completed" || (camp.end_date || camp.start_date) < today;
  const visibleCamps = camps.filter((camp) => camp.status !== "draft");
  const upcoming = visibleCamps
    .filter((camp) => !isArchived(camp))
    .slice()
    .sort(
      (a, b) =>
        new Date(a.start_date).getTime() - new Date(b.start_date).getTime(),
    );
  const past = visibleCamps
    .filter(isArchived)
    .slice()
    .sort((a, b) => {
      const aEnd = new Date(a.end_date || a.start_date).getTime();
      const bEnd = new Date(b.end_date || b.start_date).getTime();
      // Для прошедших: сверху самые недавно завершившиеся
      return bEnd - aEnd;
    });

  return (
    <div className="space-y-8 md:space-y-16 pb-12">
      <header className="space-y-4">
        <h1 className="section-title">Кэмпы Gabi Club</h1>
        <p className="section-subtitle">
          {siteTexts["camps.intro"]}
        </p>
        {/* Mobile-only CTA under description */}
        <LeadCtaButton
          label="Оставить заявку"
          className="btn-primary w-full md:hidden"
          source="camps-list"
          initial={{ preferred_direction: "Кэмпы", message: "Расскажите мне о предстоящих кэмпах" }}
        />
      </header>

      <section className="space-y-6">
        <div className="flex items-center justify-between">
          <h2 className="text-2xl font-semibold text-gabi-dark">Ближайшие кэмпы</h2>
          <div className="hidden md:inline-block">
            <LeadCtaButton
              label="Оставить заявку"
              className="btn-primary"
              source="camps-list"
              initial={{ preferred_direction: "Кэмпы", message: "Расскажите мне о предстоящих кэмпах" }}
            />
          </div>
        </div>
        <div className="grid gap-6 md:grid-cols-2">
          {upcoming.map((camp) => (
            <CampCard key={camp.id} camp={camp} />
          ))}
          {upcoming.length === 0 && (
            <p className="text-sm text-slate-500">Скоро добавим новые поездки.</p>
          )}
        </div>
      </section>

      <section className="space-y-6">
        <h2 className="text-2xl font-semibold text-gabi-dark">Прошедшие кэмпы</h2>
        <div className="grid gap-6 md:grid-cols-2">
          {past.map((camp) => (
            <CampCard key={camp.id} camp={camp} archived />
          ))}
          {past.length === 0 && <p className="text-sm text-slate-500">Пока нет завершённых кэмпов.</p>}
        </div>
      </section>
    </div>
  );
}
