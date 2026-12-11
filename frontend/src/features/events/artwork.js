import technology from '../../assets/event-artwork/technology.svg';
import music from '../../assets/event-artwork/music.svg';
import business from '../../assets/event-artwork/business.svg';
import art from '../../assets/event-artwork/art.svg';
import sports from '../../assets/event-artwork/sports.svg';
import education from '../../assets/event-artwork/education.svg';
import food from '../../assets/event-artwork/food.svg';

const artwork = { technology, music, business, art, sports, education, food };

export function eventArtwork(category = '') {
  const key = category.trim().toLowerCase();
  return artwork[key] || technology;
}
