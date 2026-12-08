// Gift metadata for every Lottie file in public/assets/animations.
// `art` in case/upgrade tables is one of these keys. Values are in stars and
// mirror GIFT_CATALOG in app/api/games.py.

export const GIFTS = {
  'virus-good-K0khb3sp': { label: 'Антивирус', emoji: '🧪', tier: 'rare', value: 40 },
  'minecraft-block-CiRkSOs6': { label: 'Блок', emoji: '🟫', tier: 'common', value: 50 },
  'star-CoPB0XrJ': { label: 'Звезда', emoji: '⭐', tier: 'rare', value: 50 },
  'telegram-gift-sticker-1-B0bPyv5m': { label: 'Стикер I', emoji: '🎁', tier: 'common', value: 55 },
  'telegram-gift-sticker-5-BAGAiB2D': { label: 'Сердце', emoji: '❤️', tier: 'epic', value: 100 },
  InstantRamen: { label: 'Рамен', emoji: '🍜', tier: 'common', value: 100 },
  'peach-animation-DiUY_FhD': { label: 'Персик', emoji: '🍑', tier: 'rare', value: 120 },
  'snake-box': { label: 'Змеиный бокс', emoji: '🐍', tier: 'rare', value: 160 },
  'telegram-gift-sticker-14-DkPuZ38B': { label: 'Pepe-стикер', emoji: '🐸', tier: 'rare', value: 180 },
  'bunny-anim-d6GrZl2p': { label: 'Мишка', emoji: '🧸', tier: 'rare', value: 250 },
  'virus-box-DcR_E7bm': { label: 'Вирус-бокс', emoji: '☣️', tier: 'epic', value: 280 },
  'pepe-karate-CBS7k17P': { label: 'Pepe Karate', emoji: '🥋', tier: 'rare', value: 450 },
  'gold-frog-animation-DXkno6KH': { label: 'Золотая жаба', emoji: '🐸', tier: 'legendary', value: 900 },
  'virus-spin-DX6nhKtj': { label: 'Вирус-спин', emoji: '🦠', tier: 'epic', value: 1200 },
  'arena-gift-COM6Xf24': { label: 'Кубок', emoji: '🏆', tier: 'epic', value: 2000 },
  'pepe-gift-BWF9pZUK': { label: 'Pepe Gift', emoji: '🐸', tier: 'epic', value: 4200 },
  'slot-machine-sticker-h-Hzp_eD': { label: 'Слот-машина', emoji: '🎰', tier: 'legendary', value: 11000 },
  'diamonds-animation-H5_uiRtF': { label: 'Алмаз', emoji: '💎', tier: 'legendary', value: 30000 },
  'nft-hypno-lollipop-reward': { label: 'Леденец NFT', emoji: '🍭', tier: 'common', value: 400 },
  'nft-vintage-cigar-spectral-smoke': { label: 'Сигара NFT', emoji: '🚬', tier: 'common', value: 600 },
  'nft-jelly-bunny-sticky-red': { label: 'Заяц NFT', emoji: '🐰', tier: 'common', value: 800 },
  'nft-diamond-ring-graffiti': { label: 'Кольцо NFT', emoji: '💍', tier: 'rare', value: 1500 },
  'nft-plush-pepe-ninja-mike': { label: 'Pepe Ninja', emoji: '🥷', tier: 'rare', value: 1800 },
  'nft-restless-jar-gift-holder': { label: 'Банка NFT', emoji: '🫙', tier: 'rare', value: 2500 },
  'nft-magic-potion-deep-freeze': { label: 'Зелье NFT', emoji: '⚗️', tier: 'epic', value: 3500 },
  'nft-lunar-snake-hot-cherry': { label: 'Змей NFT', emoji: '🐍', tier: 'epic', value: 4000 },
  'nft-heroic-helmet-dynamo': { label: 'Шлем NFT', emoji: '⚔️', tier: 'epic', value: 6000 },
  'nft-stellar-rocket-mission-uranus': { label: 'Ракета NFT', emoji: '🚀', tier: 'epic', value: 9000 },
  'nft-crystal-ball-the-seeker': { label: 'Шар NFT', emoji: '🔮', tier: 'legendary', value: 12000 },
  'nft-genie-lamp-aladdin': { label: 'Лампа NFT', emoji: '🧞', tier: 'legendary', value: 15000 },
  'nft-money-pot-skibidi-toilet': { label: 'Горшок NFT', emoji: '🪙', tier: 'legendary', value: 20000 },
  'nft-light-sword-wrath-of-vader': { label: 'Меч NFT', emoji: '🗡️', tier: 'legendary', value: 25000 },
  'crash-anim-DFL-t0bQ': { label: 'Краш', emoji: '💥', tier: 'legendary', value: 0 },
}

const FALLBACK = { label: 'Подарок', emoji: '🎁', tier: 'common', value: 0 }

export function giftMeta(name) {
  return GIFTS[name] || { ...FALLBACK, label: name || FALLBACK.label }
}

export function giftValue(name) {
  return Number(giftMeta(name).value) || 0
}

// Upgrade catalogue: every gift except the crash effect, cheapest first.
export const GIFT_LIST = Object.entries(GIFTS)
  .filter(([art, meta]) => meta.value > 0 && art !== 'crash-anim-DFL-t0bQ')
  .map(([art, meta]) => ({ art, ...meta }))
  .sort((a, b) => a.value - b.value)

export const GIFT_NAMES = Object.keys(GIFTS)
