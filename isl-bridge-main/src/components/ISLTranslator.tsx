import { useState, useRef, useCallback, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Play, Pause, RotateCcw, Languages, Mic, MicOff } from "lucide-react";
import ThemeToggle from "./ThemeToggle";
import islDataset from "@/data/isl-dataset.json";

interface WordEntry {
  word: string;
  video_id: string;
  start_time: number;
  end_time: number;
}

const dataset: WordEntry[] = islDataset as WordEntry[];

function lookupWord(word: string): WordEntry | null {
  const clean = word.toLowerCase().replace(/[^a-z0-9]/g, "");
  return dataset.find((e) => e.word === clean) || null;
}

type WordStatus = "pending" | "active" | "done";

// Load YouTube IFrame API
function loadYouTubeAPI(): Promise<void> {
  return new Promise((resolve) => {
    if ((window as any).YT && (window as any).YT.Player) {
      resolve();
      return;
    }
    const tag = document.createElement("script");
    tag.src = "https://www.youtube.com/iframe_api";
    document.head.appendChild(tag);
    (window as any).onYouTubeIframeAPIReady = () => resolve();
  });
}

export default function ISLTranslator() {
  const [inputText, setInputText] = useState("");
  const [words, setWords] = useState<string[]>([]);
  const [currentIndex, setCurrentIndex] = useState(-1);
  const [isPlaying, setIsPlaying] = useState(false);
  const [isPaused, setIsPaused] = useState(false);
  const [playbackSpeed, setPlaybackSpeed] = useState(1);
  const [missingWord, setMissingWord] = useState<string | null>(null);
  const [hasConverted, setHasConverted] = useState(false);
  const [apiReady, setApiReady] = useState(false);
  const playerRef = useRef<any>(null);
  const abortRef = useRef(false);
  const containerRef = useRef<HTMLDivElement>(null);
  const resolveRef = useRef<(() => void) | null>(null);
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const segmentStartedRef = useRef(false);
  const [isListening, setIsListening] = useState(false);
  const recognitionRef = useRef<any>(null);

  const clearPlaybackTimer = () => {
    if (timerRef.current) {
      clearInterval(timerRef.current);
      timerRef.current = null;
    }
  };

  const resolvePendingPlayback = () => {
    const pendingResolve = resolveRef.current;
    resolveRef.current = null;
    if (pendingResolve) pendingResolve();
  };

  const interruptPlayback = () => {
    abortRef.current = true;
    segmentStartedRef.current = false;
    clearPlaybackTimer();
    resolvePendingPlayback();
  };

  // Load YT API on mount
  useEffect(() => {
    loadYouTubeAPI().then(() => setApiReady(true));
  }, []);

  // Create player once API is ready and container exists
  useEffect(() => {
    if (!apiReady || !containerRef.current || playerRef.current) return;
    playerRef.current = new (window as any).YT.Player("yt-player", {
      width: "100%",
      height: "100%",
      playerVars: {
        controls: 0,
        disablekb: 1,
        modestbranding: 1,
        rel: 0,
        showinfo: 0,
        fs: 0,
        iv_load_policy: 3,
        playsinline: 1,
      },
      events: {
        onStateChange: (event: any) => {
          const yt = (window as any).YT;
          if (event.data === yt?.PlayerState?.PLAYING) {
            segmentStartedRef.current = true;
          }

          // Only resolve after this segment actually started,
          // so stale ENDED events from previous segments can't skip words.
          if (event.data === yt?.PlayerState?.ENDED && resolveRef.current && segmentStartedRef.current) {
            segmentStartedRef.current = false;
            resolvePendingPlayback();
          }
        },
      },
    });
  }, [apiReady, hasConverted]);

  const playVideo = useCallback(
    (entry: WordEntry): Promise<void> => {
      return new Promise((resolve, reject) => {
        const player = playerRef.current;
        if (!player || !player.loadVideoById) return reject();

        clearPlaybackTimer();
        segmentStartedRef.current = false;

        resolveRef.current = () => {
          clearPlaybackTimer();
          resolve();
        };

        player.loadVideoById({
          videoId: entry.video_id,
          startSeconds: entry.start_time,
        });
        player.setPlaybackRate(playbackSpeed);

        // Poll only after segment starts; this prevents false early stops/skips.
        if (entry.end_time > entry.start_time) {
          timerRef.current = setInterval(() => {
            try {
              if (!segmentStartedRef.current || !resolveRef.current) return;
              const current = player.getCurrentTime();
              if (current >= entry.end_time - 0.05) {
                player.pauseVideo();
                segmentStartedRef.current = false;
                resolvePendingPlayback();
              }
            } catch {
              // player not ready
            }
          }, 50);
        }
      });
    },
    [playbackSpeed]
  );

  const playSequence = useCallback(
    async (wordList: string[], startFrom = 0) => {
      abortRef.current = false;
      setIsPlaying(true);
      setIsPaused(false);
      setMissingWord(null);

      for (let i = startFrom; i < wordList.length; i++) {
        if (abortRef.current) break;
        const entry = lookupWord(wordList[i]);
        setCurrentIndex(i);

        if (!entry) {
          // Finger-spell: play each letter individually
          const letters = wordList[i].toLowerCase().replace(/[^a-z]/g, "").split("");
          for (let li = 0; li < letters.length; li++) {
            if (abortRef.current) break;
            setMissingWord(`spelling "${wordList[i]}": ${letters.map((c, ci) => ci === li ? c.toUpperCase() : c).join("")}`);
            const letterEntry = lookupWord(letters[li]);
            if (letterEntry) {
              try {
                // Force stop before each letter so same-video reloads work
                if (playerRef.current?.stopVideo) playerRef.current.stopVideo();
                await new Promise((r) => setTimeout(r, 150));
                await playVideo(letterEntry);
              } catch {
                continue;
              }
            }
          }
          setMissingWord(null);
          continue;
        }

        try {
          await playVideo(entry);
        } catch {
          continue;
        }
      }

      setIsPlaying(false);
      if (!abortRef.current) setCurrentIndex(-1);
    },
    [playVideo]
  );

  const toggleListening = useCallback(() => {
    if (isListening) {
      recognitionRef.current?.stop();
      setIsListening(false);
      return;
    }

    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRecognition) {
      alert("Speech recognition is not supported in this browser.");
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = "en-US";
    recognition.interimResults = false;
    recognition.continuous = false;
    recognitionRef.current = recognition;

    recognition.onresult = (event: any) => {
      const transcript = event.results[0][0].transcript;
      setInputText((prev) => (prev ? prev + " " + transcript : transcript));
      setIsListening(false);
    };

    recognition.onerror = (e: any) => {
      console.error("Speech recognition error:", e.error);
      if (e.error === "not-allowed") {
        alert("Microphone access denied. Please allow microphone permissions in your browser.");
      }
      setIsListening(false);
    };
    recognition.onend = () => setIsListening(false);

    recognition.start();
    setIsListening(true);
  }, [isListening]);

  const handleConvert = () => {
    const parsed = inputText
      .trim()
      .split(/\s+/)
      .filter((w) => w.length > 0);
    if (parsed.length === 0) return;
    interruptPlayback();
    if (playerRef.current?.stopVideo) playerRef.current.stopVideo();
    setWords(parsed);
    setHasConverted(true);
    setCurrentIndex(-1);
    setIsPlaying(false);
    setIsPaused(false);
  };

  const handlePlay = () => {
    if (isPaused && playerRef.current) {
      playerRef.current.playVideo();
      setIsPaused(false);
      return;
    }
    playSequence(words, currentIndex > 0 ? currentIndex : 0);
  };

  const handlePause = () => {
    if (playerRef.current && isPlaying) {
      playerRef.current.pauseVideo();
      setIsPaused(true);
    }
  };

  const handleReset = () => {
    interruptPlayback();
    if (playerRef.current?.stopVideo) playerRef.current.stopVideo();
    setCurrentIndex(-1);
    setIsPlaying(false);
    setIsPaused(false);
    setMissingWord(null);
  };

  const handleWordClick = (index: number) => {
    interruptPlayback();
    if (playerRef.current?.stopVideo) playerRef.current.stopVideo();
    setTimeout(() => playSequence(words, index), 150);
  };

  const handleSpeedChange = (speed: number) => {
    setPlaybackSpeed(speed);
    if (playerRef.current?.setPlaybackRate) {
      playerRef.current.setPlaybackRate(speed);
    }
  };

  const getWordStatus = (index: number): WordStatus => {
    if (currentIndex === -1) return "pending";
    if (index < currentIndex) return "done";
    if (index === currentIndex) return "active";
    return "pending";
  };

  return (
    <div className="min-h-screen bg-background font-sans">
      {/* Header */}
      <header className="border-b border-border/60 bg-card">
        <div className="mx-auto max-w-4xl px-6 py-5 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-primary text-primary-foreground">
              <Languages className="h-5 w-5" />
            </div>
            <div>
              <h1 className="text-xl font-bold tracking-tight text-foreground leading-none">
                Beyond
              </h1>
              <p className="text-sm text-muted-foreground mt-0.5">
                Indian Sign Language Translator
              </p>
            </div>
          </div>
          <ThemeToggle />
        </div>
      </header>

      <main className="mx-auto max-w-4xl px-6 py-8 space-y-8">
        {/* Input Section */}
        <section className="animate-fade-up" style={{ animationDelay: "0ms" }}>
          <label htmlFor="sentence-input" className="block text-sm font-semibold text-foreground mb-2">
            Enter an English sentence
          </label>
          <div className="flex gap-3">
            <div className="relative flex-1">
              <input
                id="sentence-input"
                type="text"
                value={inputText}
                onChange={(e) => setInputText(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && handleConvert()}
                placeholder="e.g. she eat food morning"
                className="w-full rounded-xl border border-input bg-card px-4 py-3 pr-12 text-base text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring/40 transition-shadow"
              />
              <Button
                variant="ghost"
                size="icon"
                onClick={toggleListening}
                className={`absolute right-1.5 top-1/2 -translate-y-1/2 rounded-lg h-8 w-8 ${isListening ? "text-red-500 animate-pulse" : "text-muted-foreground"}`}
                aria-label={isListening ? "Stop listening" : "Start voice input"}
              >
                {isListening ? <MicOff className="h-4 w-4" /> : <Mic className="h-4 w-4" />}
              </Button>
            </div>
            <Button
              onClick={handleConvert}
              disabled={!inputText.trim()}
              size="lg"
              className="rounded-xl px-6 font-semibold active:scale-[0.97] transition-transform"
            >
              Convert to ISL
            </Button>
          </div>
          <p className="text-xs text-muted-foreground mt-2">
            {dataset.length} words available · try: hello, mother, father, school, love, eat, morning
          </p>
        </section>

        {/* Words Bar */}
        {hasConverted && words.length > 0 && (
          <section className="animate-fade-up" style={{ animationDelay: "80ms" }}>
            <p className="text-sm font-medium text-muted-foreground mb-3">
              Words · click any word to jump
            </p>
            <div className="flex flex-wrap gap-2">
              {words.map((w, i) => {
                const status = getWordStatus(i);
                const found = !!lookupWord(w);
                return (
                  <button
                    key={i}
                    onClick={() => handleWordClick(i)}
                    disabled={false}
                    className={`
                      relative rounded-lg px-3.5 py-1.5 text-sm font-semibold transition-all duration-200
                      active:scale-95 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring
                      ${
                        status === "active"
                          ? "bg-primary text-primary-foreground shadow-lg shadow-primary/25"
                          : status === "done"
                          ? "bg-secondary text-secondary-foreground"
                          : found
                          ? "bg-muted text-muted-foreground hover:bg-muted/80 cursor-pointer"
                          : "bg-amber-500/10 text-amber-700 dark:text-amber-400 cursor-pointer italic"
                      }
                    `}
                  >
                    {w}
                    {status === "active" && (
                      <span className="absolute -bottom-0.5 left-1/2 -translate-x-1/2 h-0.5 w-4 rounded-full bg-primary-foreground" />
                    )}
                  </button>
                );
              })}
            </div>
          </section>
        )}

        {/* Video Player */}
        {hasConverted && (
          <section className="animate-fade-up" style={{ animationDelay: "160ms" }}>
            <div className="rounded-2xl border border-border bg-card overflow-hidden shadow-sm">
              {/* Video container */}
              <div ref={containerRef} className="relative aspect-video bg-foreground/5">
                <div id="yt-player" className="w-full h-full" />

                {!isPlaying && currentIndex === -1 && (
                  <div className="absolute inset-0 flex flex-col items-center justify-center gap-3 bg-card/90 backdrop-blur-sm z-10">
                    <div className="h-16 w-16 rounded-full bg-primary/10 flex items-center justify-center">
                      <Play className="h-7 w-7 text-primary ml-1" />
                    </div>
                    <p className="text-sm text-muted-foreground font-medium">
                      Press play to start ISL translation
                    </p>
                  </div>
                )}

                {/* Current word subtitle */}
                {isPlaying && currentIndex >= 0 && (
                  <div className="absolute bottom-4 left-1/2 -translate-x-1/2 bg-foreground/75 text-background px-4 py-1.5 rounded-lg text-sm font-semibold backdrop-blur-sm z-10 pointer-events-none">
                    {missingWord ? `✋ ${missingWord}` : words[currentIndex]}
                  </div>
                )}
              </div>

              {/* Controls */}
              <div className="flex items-center justify-between px-5 py-3 border-t border-border/60">
                <div className="flex items-center gap-2">
                  {!isPlaying || isPaused ? (
                    <Button variant="ghost" size="icon" onClick={handlePlay} disabled={words.length === 0} className="rounded-lg active:scale-95">
                      <Play className="h-5 w-5" />
                    </Button>
                  ) : (
                    <Button variant="ghost" size="icon" onClick={handlePause} className="rounded-lg active:scale-95">
                      <Pause className="h-5 w-5" />
                    </Button>
                  )}
                  <Button variant="ghost" size="icon" onClick={handleReset} className="rounded-lg active:scale-95">
                    <RotateCcw className="h-4 w-4" />
                  </Button>
                </div>

                {/* Speed control */}
                <div className="flex items-center gap-1.5">
                  <span className="text-xs text-muted-foreground font-medium">Speed</span>
                  {[0.5, 1, 1.5, 2].map((s) => (
                    <button
                      key={s}
                      onClick={() => handleSpeedChange(s)}
                      className={`rounded-md px-2 py-1 text-xs font-semibold transition-colors ${
                        playbackSpeed === s
                          ? "bg-primary text-primary-foreground"
                          : "text-muted-foreground hover:bg-muted"
                      }`}
                    >
                      {s}×
                    </button>
                  ))}
                </div>
              </div>
            </div>
          </section>
        )}

        {/* Info */}
        {!hasConverted && (
          <section className="animate-fade-up text-center py-16" style={{ animationDelay: "120ms" }}>
            <div className="mx-auto max-w-sm space-y-3">
              <div className="mx-auto h-14 w-14 rounded-2xl bg-primary/10 flex items-center justify-center">
                <Languages className="h-7 w-7 text-primary" />
              </div>
              <h2 className="text-lg font-bold text-foreground">How it works</h2>
              <p className="text-sm text-muted-foreground leading-relaxed">
                Type a sentence in English, and each word will be translated into its Indian Sign Language video equivalent, played sequentially one after another.
              </p>
            </div>
          </section>
        )}
      </main>
    </div>
  );
}
