// Kadirli Gündem – Lezzetler v4 tasarım sabitleri
// Tasarım koordinatları 1080×1920'dir; 4K çıktı `--scale=2` ile alınır (yazılar ve grafikler
// 2160×3840'ta yeniden çizilir, büyütülmez).

export const FPS = 30;
export const W = 1080;
export const H = 1920;

export const C = {
  navy: '#001630',
  navySoft: '#0B2447',
  red: '#C8101A',
  white: '#FFFFFF',
  offWhite: '#F6EFE4',
  amber: '#F2B33D',
  amberDeep: '#D9892B',
  ink: '#0D0907',
  inkWarm: '#1A110B',
};

export const F = {
  sans: "'Montserrat', 'Inter', sans-serif",
  serif: "'Playfair Display', Georgia, serif",
};

// Instagram Reels güvenli alanı (1080×1920 üzerinde)
export const SAFE = {
  top: 210,
  bottom: 1540, // bu çizginin altı arayüz (açıklama, butonlar)
  left: 72,
  right: 150, // sağdaki beğen/yorum/paylaş sütunu
};

export const sec = (s: number) => Math.round(s * FPS);
