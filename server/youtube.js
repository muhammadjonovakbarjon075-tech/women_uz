// YouTube Data API v3 orqali parvarish mavzulari bo'yicha HAQIQIY eng ko'p ko'rilgan videolarni olish.
// Raqamlar (ko'rishlar, layklar) to'g'ridan-to'g'ri YouTube'dan keladi — hech narsa o'ylab topilmaydi.
// Kalit: YOUTUBE_API_KEY muhit o'zgaruvchisi (Google Cloud Console → YouTube Data API v3).
//
// "Foydalilik" ko'rsatkichi: layk/ko'rish nisbati × log10(ko'rishlar).
// Shunchaki mashhur emas, balki tomoshabinlar haqiqatan "foydali" deb baholaganlari yuqoriga chiqadi.

export const TOPICS = {
  thick: { label: 'Soch qalinlashtirish', queries: ['маска для густоты волос', 'hair thickening routine at home'] },
  growth: { label: 'Soch o\'sishi', queries: ['быстрый рост волос маска', 'hair growth tips scalp care'] },
  lashes: { label: 'Kiprik va qosh', queries: ['рост ресниц в домашних условиях', 'grow longer eyelashes naturally'] },
  masks: { label: 'Uy maskalari', queries: ['домашняя маска для волос', 'diy hair mask for damaged hair'] },
};

const API = 'https://www.googleapis.com/youtube/v3';

export const usefulness = (v) => {
  if (!v.views) return 0;
  const ratio = (v.likes ?? 0) / v.views;
  return ratio * Math.log10(v.views + 1);
};

async function get(path, params, key) {
  const url = new URL(`${API}/${path}`);
  Object.entries(params).forEach(([k, v]) => url.searchParams.set(k, v));
  // Kalitni sarlavhada yuboramiz (URL'da emas) — loglarga tushib qolmaydi
  const res = await fetch(url, { headers: { 'X-Goog-Api-Key': key }, signal: AbortSignal.timeout(15_000) });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error?.message ?? `YouTube API: ${res.status}`);
  return data;
}

/** Bitta mavzu uchun eng yaxshi `limit` ta video */
export async function fetchTopic(topic, key, limit = 8) {
  const t = TOPICS[topic];
  if (!t) throw new Error('Noma\'lum mavzu');
  const ids = new Set();
  for (const q of t.queries) {
    const r = await get('search', { part: 'id', q, type: 'video', order: 'viewCount', maxResults: 20, safeSearch: 'strict', videoDuration: 'medium' }, key);
    r.items?.forEach((it) => it.id?.videoId && ids.add(it.id.videoId));
  }
  if (!ids.size) return [];
  const r = await get('videos', { part: 'snippet,statistics', id: [...ids].slice(0, 50).join(',') }, key);
  return (r.items ?? [])
    .map((v) => ({
      topic,
      youtube_id: v.id,
      title: v.snippet.title,
      channel: v.snippet.channelTitle,
      published_at: v.snippet.publishedAt,
      views: Number(v.statistics.viewCount ?? 0),
      likes: v.statistics.likeCount != null ? Number(v.statistics.likeCount) : null,
      comments: v.statistics.commentCount != null ? Number(v.statistics.commentCount) : null,
      source: 'api',
    }))
    .filter((v) => v.likes != null && v.views > 10_000) // layklari yashirilganlarni chiqarib tashlaymiz
    .sort((a, b) => usefulness(b) - usefulness(a))
    .slice(0, limit);
}

/** YouTube havolasidan video ID */
export function parseYoutubeId(input) {
  const s = String(input ?? '').trim();
  if (/^[\w-]{11}$/.test(s)) return s;
  try {
    const u = new URL(s);
    if (u.hostname.endsWith('youtu.be')) return u.pathname.slice(1, 12);
    if (u.searchParams.get('v')) return u.searchParams.get('v').slice(0, 11);
    const m = u.pathname.match(/\/(shorts|embed|live)\/([\w-]{11})/);
    if (m) return m[2];
  } catch {}
  return null;
}

/** Qo'lda qo'shilgan video uchun statistikani olish (kalit bo'lsa) */
export async function fetchVideoStats(id, key) {
  const r = await get('videos', { part: 'snippet,statistics', id }, key);
  const v = r.items?.[0];
  if (!v) return null;
  return {
    title: v.snippet.title, channel: v.snippet.channelTitle, published_at: v.snippet.publishedAt,
    views: Number(v.statistics.viewCount ?? 0),
    likes: v.statistics.likeCount != null ? Number(v.statistics.likeCount) : null,
    comments: v.statistics.commentCount != null ? Number(v.statistics.commentCount) : null,
  };
}
