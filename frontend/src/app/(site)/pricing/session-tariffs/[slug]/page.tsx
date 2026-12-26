import { notFound } from "next/navigation";

import LeadCtaButton from "@/components/LeadCtaButton";
import { getDirectionTariff } from "@/lib/api";

export const dynamic = "force-dynamic";

export default async function DirectionTariffPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const tariff = await getDirectionTariff((await params).slug);
  if (!tariff) notFound();

  const price = (amount: number) => amount.toLocaleString("ru-RU") + " ₽";
  const request = (
    <LeadCtaButton
      label="Узнать подробнее"
      className="btn-primary w-full sm:w-auto"
      source={'session-tariff-' + tariff.id}
      initial={{
        preferred_direction: tariff.title,
        message: 'Хочу узнать подробнее о тарифе «' + tariff.title + '»',
      }}
    />
  );

  return (
    <article className="space-y-10 pb-16">
      <header className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
        <div className="min-w-0 space-y-4">
          <h1 className="section-title max-w-4xl [overflow-wrap:anywhere]">{tariff.title}</h1>
          {tariff.prices[0] && (
            <p className="font-display text-4xl text-gabi-blue">
              {tariff.prices.length > 1 && "от "}{price(tariff.prices[0].price)}
            </p>
          )}
        </div>
        <div className="shrink-0">{request}</div>
      </header>
      <p className="whitespace-pre-line text-lg leading-8 text-slate-600">{tariff.description}</p>
      <div className="divide-y divide-slate-200">
        {tariff.detail_items?.map((item) => (
          <details key={item.id} className="group py-4">
            <summary className="flex cursor-pointer list-none items-center justify-between gap-6 font-display uppercase text-gabi-dark">
              {item.subtitle}
              <span aria-hidden className="text-2xl text-gabi-blue group-open:rotate-45">+</span>
            </summary>
            <p className="mt-4 whitespace-pre-line leading-8 text-slate-600">{item.description}</p>
          </details>
        ))}
      </div>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {tariff.prices.map((option) => (
          <div className="card-surface flex flex-col justify-between gap-3" key={option.id}>
            <p className="text-slate-600">{option.label}</p>
            <p className="text-2xl font-semibold text-gabi-blue">{price(option.price)}</p>
          </div>
        ))}
      </div>
      {request}
    </article>
  );
}
