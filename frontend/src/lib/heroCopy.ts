// The two intro captions and the background photographs have independent slide counts.
export function heroCopySlides(description?: string) {
  return (description ?? "")
    .split(/\r?\n\s*\r?\n/)
    .map((paragraph) => paragraph.trim())
    .filter(Boolean)
    .slice(0, 2);
}
