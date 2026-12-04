import {getInputProps, staticFile} from 'remotion';

/**
 * Kaynak seçimi. Varsayılan (Full HD render): 1080×1920'ye lanczos ile indirilmiş, sık anahtar kareli
 * yüksek kaliteli kopyalar (public/hd). Çıktı 1080p olduğundan görüntü kaybı yoktur; tarayıcı 4K
 * video çözmek zorunda kalmaz. 4K render: --props='{"hq":true}' ile orijinal kaynaklar kullanılır.
 */
const HQ = Boolean((getInputProps() as {hq?: boolean}).hq);
const HD: Record<string, string> = {
  'video/t_dovme.mp4': 'hd/t_dovme.mp4',
  'video/t_lohusa.mp4': 'hd/t_lohusa.mp4',
  'video/t_yayla.mp4': 'hd/t_yayla.mp4',
  'video/t_eller.mp4': 'hd/t_eller.mp4',
  'video/t_defter.mp4': 'hd/t_defter.mp4',
  'video/sac_kullanici.mp4': 'hd/sac_kullanici.mp4',
  'img/sabir_sucuk_ekmek.jpg': 'hd/sabir_sucuk_ekmek.jpg',
  'img/sabir_sucuk_tile.jpg': 'hd/sabir_sucuk_tile.jpg',
};
const UHD: Record<string, string> = {
  'img/sabir_sucuk_tile.jpg': 'img/sabir_sucuk_ekmek.jpg',
};
export const asset = (p: string) => staticFile(HQ ? UHD[p] ?? p : HD[p] ?? p);
