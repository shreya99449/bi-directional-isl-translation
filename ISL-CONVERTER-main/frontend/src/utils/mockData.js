// Mock ISL signs database
const islSigns = {
  // Common words with ISL signs
  words: [
    'hello', 'goodbye', 'thank', 'you', 'please', 'sorry', 'yes', 'no',
    'help', 'food', 'water', 'home', 'family', 'friend', 'love', 'happy',
    'sad', 'good', 'bad', 'big', 'small', 'hot', 'cold', 'day', 'night',
    'morning', 'evening', 'mother', 'father', 'brother', 'sister', 'name',
    'age', 'time', 'today', 'tomorrow', 'yesterday', 'need', 'want', 'like'
  ],
  
  // Alphabet for letter-by-letter spelling
  alphabet: [
    'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm',
    'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z'
  ]
};

// Mock ISL to text recognition (random signs)
export const mockISLRecognition = () => {
  const allSigns = [...islSigns.words, ...islSigns.alphabet];
  return allSigns[Math.floor(Math.random() * allSigns.length)];
};

// Convert text to ISL signs
export const getISLSignsForText = (text) => {
  const words = text.toLowerCase().trim().split(/\s+/);
  const signs = [];

  words.forEach(word => {
    // Remove punctuation
    const cleanWord = word.replace(/[^a-z]/g, '');
    
    if (!cleanWord) return;

    // Check if word exists in ISL dictionary
    if (islSigns.words.includes(cleanWord)) {
      signs.push({
        word: cleanWord,
        type: 'word',
        animation: `isl_${cleanWord}.mp4` // Mock animation file
      });
    } else {
      // Spell out word letter by letter
      for (const letter of cleanWord) {
        if (islSigns.alphabet.includes(letter)) {
          signs.push({
            word: letter.toUpperCase(),
            type: 'letter',
            animation: `isl_${letter}.mp4` // Mock animation file
          });
        }
      }
    }
  });

  return signs;
};

// Mock dataset information
export const datasetInfo = {
  islToText: {
    name: 'ISL Recognition Dataset',
    source: 'Kaggle + Roboflow',
    images: 41000,
    accuracy: 98,
    classes: ['alphabets', 'words', 'phrases'],
    trainingHours: 34
  },
  textToISL: {
    name: 'ISL Animated Videos Dataset',
    source: 'Kaggle',
    videos: 150,
    resolution: '1280x720',
    signs: [...islSigns.words, ...islSigns.alphabet].length
  }
};
