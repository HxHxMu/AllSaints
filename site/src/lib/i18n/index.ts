// UI words and URLs for each language: paths.ts (addresses), en.ts and es.ts (words, one per line).
import type { Lang } from "../episodes";
import { en } from "./en";
import { es } from "./es";
export { paths } from "./paths";

export const t = { en, es } satisfies Record<Lang, Record<string, unknown>>;
