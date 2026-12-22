/**
 * Everything guests read or see that is specific to this wedding.
 * This is the only file you need to edit. Photos go in `public/photos`,
 * music in `public/audio`; refer to them as `/photos/name.jpg`.
 */
export interface TimelineEntry {
  time: string
  title: string
  note: string
}

export interface WeddingEvent {
  name: string
  date: string
  venue: string
  /** Leave out until decided. */
  dress?: string
  timeline: TimelineEntry[]
}

export interface Wedding {
  partnerOne: { first: string; last: string }
  partnerTwo: { first: string; last: string }
  /** Two or three characters pressed into the wax seal. */
  monogram: string
  familiesLine: string
  /** Countdown target: ISO 8601 with UTC offset, e.g. 2027-02-12T18:00:00+05:30 */
  date: string
  displayDate: string
  venue: { name: string; city: string; paragraphs: string[]; mapUrl: string }
  /** Photo under the scratch card. `null` shows a placeholder. */
  photo: {
    src: string
    alt: string
    /** 1 shows the whole picture; larger moves closer. */
    zoom?: number
    /** Point to move toward: across, then down. */
    focus?: string
  } | null
  day: { title: [string, string]; intro: string; events: WeddingEvent[] }
  dressCode: { style: string; text: string }
  /** Background music. `null` hides the sound button. */
  audio: string | null
}

export const wedding: Wedding = {
  partnerOne: { first: 'Mansi', last: 'Dave' },
  partnerTwo: { first: 'Mohit', last: 'Bavishi' },
  monogram: 'M&M',
  familiesLine: 'Together with their families',
  date: '2027-02-12T18:00:00+05:30',
  displayDate: '12 February 2027',
  venue: {
    name: 'Rajwadu',
    city: 'Ahmedabad, Gujarat',
    paragraphs: [
      'Join us among the stone walls, carved pavilions and gardens of Rajwadu, a heritage-style village in the heart of Ahmedabad.',
      'Malav Talav, near Jivraj Tolnaka, Ahmedabad. Celebrations begin at 6:00 pm.',
    ],
    mapUrl: 'https://share.google/wTv8U0s7wuc3RKhEj',
  },
  photo: { src: '/photos/MansiMohit.jpeg', alt: 'Mansi and Mohit laughing together on a boat', zoom: 1.85, focus: '18% 57%' },
  day: {
    title: ['The', 'Day'],
    intro: 'From the first song to the last dance',
    events: [
      {
        name: 'Celebrations begin',
        date: 'Friday, 12 February 2027',
        venue: 'Rajwadu, Ahmedabad',
        timeline: [{ time: '6:00 pm', title: 'Onwards', note: 'Full schedule coming soon' }],
      },
    ],
  },
  dressCode: {
    style: 'Formal Attire',
    text: 'We would love our guests to embrace the occasion in elegant festive or evening wear. Dress beautifully, feel comfortable, and come ready to celebrate with us.',
  },
  audio: null,
}
