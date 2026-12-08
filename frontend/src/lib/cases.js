// Case tables mirror app/api/games.py. Backend is authoritative for outcomes.
// Every prize `name` is a Lottie file name from public/assets/animations.

export const CASES = [
  {
    id: 'bear-ring',
    name: 'Мишка и Кольцо',
    tagline: 'Классика стола',
    price: 160,
    cover: 'bunny-anim-d6GrZl2p',
    accent: '#ffcf5a',
    prizes: [
      { name: 'bunny-anim-d6GrZl2p', chance: 70 },
      { name: 'diamonds-animation-H5_uiRtF', chance: 30 },
    ],
  },
  {
    id: 'heart-diamond',
    name: 'Сердце и Алмаз',
    tagline: 'Красная линия',
    price: 160,
    cover: 'telegram-gift-sticker-5-BAGAiB2D',
    accent: '#ff6f91',
    prizes: [
      { name: 'telegram-gift-sticker-5-BAGAiB2D', chance: 75 },
      { name: 'diamonds-animation-H5_uiRtF', chance: 25 },
    ],
  },
  {
    id: 'bear-cup',
    name: 'Мишка и Кубок',
    tagline: 'Финальный стол',
    price: 180,
    cover: 'bunny-anim-d6GrZl2p',
    accent: '#9dff6a',
    prizes: [
      { name: 'bunny-anim-d6GrZl2p', chance: 75 },
      { name: 'arena-gift-COM6Xf24', chance: 25 },
    ],
  },
  {
    id: 'virus-outbreak',
    name: 'Virus Outbreak',
    tagline: 'Био-серия',
    price: 250,
    cover: 'virus-box-DcR_E7bm',
    accent: '#9dff6a',
    prizes: [
      { name: 'virus-good-K0khb3sp', chance: 30 },
      { name: 'minecraft-block-CiRkSOs6', chance: 22 },
      { name: 'snake-box', chance: 18 },
      { name: 'telegram-gift-sticker-1-B0bPyv5m', chance: 12 },
      { name: 'pepe-karate-CBS7k17P', chance: 9 },
      { name: 'virus-box-DcR_E7bm', chance: 5 },
      { name: 'virus-spin-DX6nhKtj', chance: 3 },
      { name: 'arena-gift-COM6Xf24', chance: 1 },
    ],
  },
  {
    id: 'minecraft-cave',
    name: 'Minecraft Cave',
    tagline: 'Шахта',
    price: 300,
    cover: 'minecraft-block-CiRkSOs6',
    accent: '#b08a5a',
    prizes: [
      { name: 'minecraft-block-CiRkSOs6', chance: 35 },
      { name: 'InstantRamen', chance: 25 },
      { name: 'snake-box', chance: 15 },
      { name: 'virus-box-DcR_E7bm', chance: 10 },
      { name: 'pepe-karate-CBS7k17P', chance: 8 },
      { name: 'slot-machine-sticker-h-Hzp_eD', chance: 4 },
      { name: 'diamonds-animation-H5_uiRtF', chance: 2 },
      { name: 'arena-gift-COM6Xf24', chance: 1 },
    ],
  },
  {
    id: 'telegram-gifts',
    name: 'Telegram Gifts',
    tagline: 'Стикерпак',
    price: 500,
    cover: 'telegram-gift-sticker-14-DkPuZ38B',
    accent: '#8fc6ff',
    prizes: [
      { name: 'telegram-gift-sticker-1-B0bPyv5m', chance: 30 },
      { name: 'telegram-gift-sticker-5-BAGAiB2D', chance: 22 },
      { name: 'telegram-gift-sticker-14-DkPuZ38B', chance: 18 },
      { name: 'InstantRamen', chance: 12 },
      { name: 'peach-animation-DiUY_FhD', chance: 8 },
      { name: 'gold-frog-animation-DXkno6KH', chance: 5 },
      { name: 'pepe-gift-BWF9pZUK', chance: 3 },
      { name: 'slot-machine-sticker-h-Hzp_eD', chance: 1.5 },
      { name: 'diamonds-animation-H5_uiRtF', chance: 0.5 },
    ],
  },
  {
    id: 'diamond-vault',
    name: 'Diamond Vault',
    tagline: 'VIP-хранилище',
    price: 1000,
    cover: 'nft-crystal-ball-the-seeker',
    accent: '#8fe6ff',
    prizes: [
      { name: 'star-CoPB0XrJ', chance: 24 },
      { name: 'peach-animation-DiUY_FhD', chance: 19 },
      { name: 'bunny-anim-d6GrZl2p', chance: 14 },
      { name: 'telegram-gift-sticker-14-DkPuZ38B', chance: 10 },
      { name: 'nft-diamond-ring-graffiti', chance: 6 },
      { name: 'gold-frog-animation-DXkno6KH', chance: 8 },
      { name: 'nft-genie-lamp-aladdin', chance: 4 },
      { name: 'arena-gift-COM6Xf24', chance: 5 },
      { name: 'pepe-gift-BWF9pZUK', chance: 3 },
      { name: 'nft-light-sword-wrath-of-vader', chance: 2 },
      { name: 'nft-plush-pepe-ninja-mike', chance: 1.5 },
      { name: 'slot-machine-sticker-h-Hzp_eD', chance: 1.5 },
      { name: 'nft-crystal-ball-the-seeker', chance: 1.5 },
      { name: 'diamonds-animation-H5_uiRtF', chance: 0.5 },
    ],
  },
]

export function findCase(id) {
  return CASES.find((entry) => entry.id === id) || CASES[0]
}

export const SLOT_SYMBOLS = [
  { name: 'diamonds-animation-H5_uiRtF', multiplier: 50, weight: 3 },
  { name: 'pepe-gift-BWF9pZUK', multiplier: 20, weight: 7 },
  { name: 'star-CoPB0XrJ', multiplier: 10, weight: 10 },
  { name: 'gold-frog-animation-DXkno6KH', multiplier: 8, weight: 12 },
  { name: 'peach-animation-DiUY_FhD', multiplier: 5, weight: 16 },
  { name: 'virus-box-DcR_E7bm', multiplier: 3, weight: 18 },
]
