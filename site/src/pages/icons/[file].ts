// Each saint's icon as a plain JPEG at a readable address (/icons/<english-slug>-icon.jpg), for Google Images:
// the page's <picture> serves hashed AVIF/WebP from /_astro/, which say nothing about the saint.
// SaintView.astro points its structured data (ImageObject) here.
import type { APIRoute } from "astro";
import { readFileSync } from "node:fs";
import { saints, iconPath } from "../../lib/episodes";

export function getStaticPaths() {
  return saints.filter((s) => s.art).map((s) => ({ params: { file: iconPath(s.slug).slice(7) }, props: { id: s.id } }));
}

export const GET: APIRoute = ({ props }) =>
  new Response(readFileSync(`${process.cwd()}/src/assets/art/${props.id}.jpg`), {
    headers: { "Content-Type": "image/jpeg" },
  });
