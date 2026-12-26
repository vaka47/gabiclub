import type { TrainingDirection } from "./types";

export const fallbackDirectionSlug = (direction: Pick<TrainingDirection, "id" | "title" | "slug">) => {
  const raw =
    (direction.slug ?? "").trim() ||
    direction.title
      .trim()
      .toLowerCase()
      .replace(/\s+/g, "-")
      .replace(/[^\p{L}\p{N}-]+/gu, "")
      .replace(/-{2,}/g, "-")
      .replace(/^-+|-+$/g, "");
  return raw || String(direction.id);
};

export const getDirectionHref = (direction: Pick<TrainingDirection, "id" | "title" | "slug">) =>
  `/trainings/${encodeURIComponent(fallbackDirectionSlug(direction))}`;
