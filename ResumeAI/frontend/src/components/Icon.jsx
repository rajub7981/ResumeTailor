const PATHS = {
  grid: 'M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z',
  upload: 'M12 16V4m0 0L7 9m5-5l5 5M4 20h16',
  briefcase: 'M3 8h18v12H3zM8 8V5h8v3M3 13h18',
  search: 'M11 4a7 7 0 100 14 7 7 0 000-14zm5 12l5 5',
  gauge: 'M4 18a9 9 0 1116 0M12 15l4-5',
  target: 'M12 3a9 9 0 100 18 9 9 0 000-18zm0 5a4 4 0 100 8 4 4 0 000-8z',
  spark: 'M12 3l2 7 7 2-7 2-2 7-2-7-7-2 7-2z',
  pen: 'M4 20l4-1L19 8l-3-3L5 16zM14 7l3 3',
  download: 'M12 4v12m0 0l-5-5m5 5l5-5M4 20h16',
  clock: 'M12 3a9 9 0 100 18 9 9 0 000-18zm0 4v5l4 2',
  user: 'M12 4a4 4 0 100 8 4 4 0 000-8zM4 21c0-4 4-6 8-6s8 2 8 6',
}

export default function Icon({ name }) {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinejoin="round" strokeLinecap="round" aria-hidden="true">
      <path d={PATHS[name]} />
    </svg>
  )
}
