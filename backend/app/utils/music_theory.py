"""Music Theory Engine - Scales, chords, progressions for electronic music.

Pure Python implementation of music theory calculations.
No external dependencies required for core functionality.
"""
import random
from typing import Dict, List, Optional, Tuple


# Note names and MIDI mapping
NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
ENHARMONIC = {'Db': 'C#', 'Eb': 'D#', 'Fb': 'E', 'Gb': 'F#', 'Ab': 'G#', 'Bb': 'A#', 'Cb': 'B'}

# Scale intervals (semitones from root)
SCALES = {
    "major": [0, 2, 4, 5, 7, 9, 11],
    "natural_minor": [0, 2, 3, 5, 7, 8, 10],
    "harmonic_minor": [0, 2, 3, 5, 7, 8, 11],
    "melodic_minor": [0, 2, 3, 5, 7, 9, 11],
    "dorian": [0, 2, 3, 5, 7, 9, 10],
    "phrygian": [0, 1, 3, 5, 7, 8, 10],
    "lydian": [0, 2, 4, 6, 7, 9, 11],
    "mixolydian": [0, 2, 4, 5, 7, 9, 10],
    "locrian": [0, 1, 3, 5, 6, 8, 10],
    "phrygian_dominant": [0, 1, 4, 5, 7, 8, 10],
    "whole_tone": [0, 2, 4, 6, 8, 10],
    "diminished": [0, 2, 3, 5, 6, 8, 9, 11],
    "pentatonic_minor": [0, 3, 5, 7, 10],
    "pentatonic_major": [0, 2, 4, 7, 9],
    "blues": [0, 3, 5, 6, 7, 10],
}

# Chord quality intervals
CHORD_QUALITIES = {
    "": [0, 4, 7],             # Major
    "m": [0, 3, 7],            # Minor
    "dim": [0, 3, 6],          # Diminished
    "aug": [0, 4, 8],          # Augmented
    "7": [0, 4, 7, 10],        # Dominant 7th
    "maj7": [0, 4, 7, 11],     # Major 7th
    "m7": [0, 3, 7, 10],       # Minor 7th
    "dim7": [0, 3, 6, 9],      # Diminished 7th
    "m7b5": [0, 3, 6, 10],     # Half-diminished
    "sus2": [0, 2, 7],         # Suspended 2nd
    "sus4": [0, 5, 7],         # Suspended 4th
    "add9": [0, 4, 7, 14],     # Add 9
    "m9": [0, 3, 7, 10, 14],   # Minor 9th
    "9": [0, 4, 7, 10, 14],    # Dominant 9th
}

# Common progressions by genre and mood
GENRE_PROGRESSIONS = {
    "techno": {
        "dark": [
            [1, 4, 6, 5],
            [1, 7, 6, 4],
            [1, 1, 4, 4],
            [1, 6, 1, 7],
        ],
        "hypnotic": [
            [1, 1, 1, 1],
            [1, 4, 1, 4],
            [1, 7, 1, 7],
        ],
        "driving": [
            [1, 5, 6, 4],
            [1, 4, 5, 5],
            [6, 7, 1, 1],
        ],
    },
    "house": {
        "groovy": [
            [2, 5, 1, 6],
            [1, 6, 4, 5],
            [4, 5, 3, 6],
        ],
        "euphoric": [
            [1, 5, 6, 4],
            [6, 4, 1, 5],
            [1, 4, 6, 5],
        ],
        "soulful": [
            [2, 5, 1, 4],
            [1, 3, 4, 5],
            [6, 2, 5, 1],
        ],
    },
    "trance": {
        "epic": [
            [6, 4, 1, 5],
            [1, 5, 6, 3],
            [6, 7, 1, 1],
        ],
        "emotional": [
            [1, 6, 3, 7],
            [6, 3, 4, 1],
            [1, 5, 6, 4],
        ],
        "euphoric": [
            [1, 5, 6, 4],
            [4, 1, 5, 6],
            [6, 4, 5, 1],
        ],
    },
    "drum_and_bass": {
        "dark": [
            [1, 7, 6, 6],
            [1, 4, 6, 7],
            [1, 1, 6, 7],
        ],
        "liquid": [
            [1, 6, 4, 5],
            [2, 5, 1, 4],
            [6, 4, 1, 5],
        ],
    },
    "ambient": {
        "dreamy": [
            [1, 4, 6, 5],
            [1, 3, 4, 1],
            [4, 6, 1, 5],
        ],
        "ethereal": [
            [1, 2, 4, 6],
            [1, 6, 4, 3],
            [4, 1, 6, 5],
        ],
    },
}


class MusicTheoryEngine:
    """Engine for music theory calculations and generation."""

    def note_to_midi(self, note: str, octave: int = 4) -> int:
        """Convert note name to MIDI number. C4 = 60."""
        note_name = note.replace('m', '').replace('#', '#').strip()
        if note_name in ENHARMONIC:
            note_name = ENHARMONIC[note_name]
        if note_name in NOTE_NAMES:
            return NOTE_NAMES.index(note_name) + (octave + 1) * 12
        return 60  # Default to C4

    def midi_to_note(self, midi: int) -> str:
        """Convert MIDI number to note name with octave."""
        octave = (midi // 12) - 1
        note = NOTE_NAMES[midi % 12]
        return f"{note}{octave}"

    def get_scale_notes(self, root: str, scale_type: str, octave: int = 4) -> List[Dict]:
        """Get all notes in a scale with MIDI numbers."""
        root_clean = root.replace('m', '').strip()
        if root_clean in ENHARMONIC:
            root_clean = ENHARMONIC[root_clean]

        root_idx = NOTE_NAMES.index(root_clean) if root_clean in NOTE_NAMES else 0
        intervals = SCALES.get(scale_type, SCALES["natural_minor"])

        notes = []
        for interval in intervals:
            midi = (octave + 1) * 12 + root_idx + interval
            name = NOTE_NAMES[(root_idx + interval) % 12]
            notes.append({
                "note_name": f"{name}{octave}",
                "midi": midi,
                "interval": interval,
                "degree": intervals.index(interval) + 1,
            })

        return notes

    def get_chord_notes(self, chord_name: str, octave: int = 3) -> List[Dict]:
        """Get MIDI notes for a chord name (e.g., 'Am7', 'C', 'F#m')."""
        # Parse chord name
        root = ""
        quality = ""

        i = 0
        if len(chord_name) > 0:
            root = chord_name[0]
            i = 1
        if i < len(chord_name) and chord_name[i] in '#b':
            root += chord_name[i]
            i += 1
        quality = chord_name[i:]

        if root in ENHARMONIC:
            root = ENHARMONIC[root]

        root_idx = NOTE_NAMES.index(root) if root in NOTE_NAMES else 0
        intervals = CHORD_QUALITIES.get(quality, CHORD_QUALITIES.get("m" if "m" in quality else "", [0, 4, 7]))

        notes = []
        for interval in intervals:
            midi = (octave + 1) * 12 + root_idx + interval
            name = NOTE_NAMES[(root_idx + interval) % 12]
            oct = octave + (interval // 12)
            notes.append({
                "note_name": f"{name}{oct}",
                "midi": midi,
                "interval": interval,
            })

        return notes

    def generate_progression(
        self,
        key: str = "Am",
        scale: str = "natural_minor",
        genre: str = "techno",
        length_bars: int = 8,
        mood: str = "dark",
    ) -> Dict:
        """Generate a chord progression for the specified genre and mood."""
        # Determine root and quality
        root = key.replace('m', '').strip()
        is_minor = 'm' in key

        if not is_minor:
            scale = "major" if scale == "natural_minor" else scale

        # Get scale notes for building chords
        scale_notes = self.get_scale_notes(root, scale, octave=3)

        # Select progression pattern
        genre_progs = GENRE_PROGRESSIONS.get(genre, GENRE_PROGRESSIONS["techno"])
        mood_progs = genre_progs.get(mood, list(genre_progs.values())[0])
        progression_degrees = random.choice(mood_progs)

        # Extend to fill bars if needed
        chords_needed = length_bars // 2  # 2 bars per chord default
        full_progression = []
        while len(full_progression) < chords_needed:
            full_progression.extend(progression_degrees)
        full_progression = full_progression[:chords_needed]

        # Build actual chords
        chords = []
        scale_intervals = SCALES.get(scale, SCALES["natural_minor"])

        for degree in full_progression:
            degree_idx = degree - 1  # 0-indexed
            chord_root_interval = scale_intervals[degree_idx % len(scale_intervals)]
            chord_root_midi = self.note_to_midi(root, 3) + chord_root_interval
            chord_root_name = NOTE_NAMES[chord_root_midi % 12]

            # Determine chord quality based on scale degree
            if is_minor or scale in ["natural_minor", "dorian", "phrygian"]:
                minor_degrees = [1, 4, 5]  # i, iv, v in minor
                major_degrees = [3, 6, 7]  # III, VI, VII
                dim_degrees = [2]          # ii°
            else:
                minor_degrees = [2, 3, 6]
                major_degrees = [1, 4, 5]
                dim_degrees = [7]

            if degree in minor_degrees:
                quality = "m"
            elif degree in dim_degrees:
                quality = "dim"
            else:
                quality = ""

            chord_name = f"{chord_root_name}{quality}"
            chord_notes = self.get_chord_notes(chord_name, octave=3)

            chords.append({
                "name": chord_name,
                "degree": degree,
                "roman": self._degree_to_roman(degree, quality),
                "notes": chord_notes,
                "duration_bars": 2,
            })

        return {
            "key": key,
            "scale": scale,
            "chords": chords,
            "total_bars": length_bars,
        }

    def generate_melody(
        self,
        key: str = "Am",
        scale: str = "natural_minor",
        melody_type: str = "lead",
        length_bars: int = 4,
        density: str = "medium",
    ) -> Dict:
        """Generate a melody using scale notes."""
        root = key.replace('m', '').strip()
        octave = 4 if melody_type in ["lead", "arpeggio"] else 2 if melody_type == "bass" else 3

        scale_notes = self.get_scale_notes(root, scale, octave)

        # Note density per bar
        density_map = {"sparse": 4, "medium": 8, "dense": 16}
        notes_per_bar = density_map.get(density, 8)
        total_notes = notes_per_bar * length_bars

        # Duration of each note in beats
        note_duration = 4.0 / notes_per_bar

        notes = []
        current_note_idx = random.randint(0, len(scale_notes) - 1)

        for i in range(total_notes):
            # Melodic movement: mostly steps, occasional leaps
            movement = random.choices(
                [-2, -1, 0, 1, 2, 3],
                weights=[0.1, 0.3, 0.15, 0.3, 0.1, 0.05],
                k=1
            )[0]

            current_note_idx = max(0, min(len(scale_notes) - 1, current_note_idx + movement))
            note = scale_notes[current_note_idx]

            # Vary velocity for human feel
            base_velocity = 90 if melody_type == "lead" else 70
            velocity = base_velocity + random.randint(-15, 15)
            velocity = max(40, min(127, velocity))

            # Occasional rests
            if random.random() < 0.1:
                continue

            notes.append({
                "note_name": note["note_name"],
                "midi": note["midi"],
                "start_time": i * note_duration,
                "duration": note_duration * random.choice([0.8, 0.9, 1.0, 1.5]),
                "velocity": velocity,
            })

        return {
            "notes": notes,
            "key": key,
            "scale": scale,
            "type": melody_type,
            "clip_length_beats": length_bars * 4,
        }

    def get_all_scales(self) -> Dict[str, List[str]]:
        """Get all available scales with their interval names."""
        result = {}
        for name, intervals in SCALES.items():
            result[name] = {
                "intervals": intervals,
                "interval_names": self._intervals_to_names(intervals),
            }
        return result

    def get_scale_info(self, root: str, scale_type: str) -> Dict:
        """Get detailed info about a specific scale."""
        notes = self.get_scale_notes(root, scale_type, octave=4)
        return {
            "root": root,
            "scale": scale_type,
            "notes": notes,
            "intervals": SCALES.get(scale_type, []),
            "genres": self._get_scale_genres(scale_type),
            "mood": self._get_scale_mood(scale_type),
        }

    def _degree_to_roman(self, degree: int, quality: str) -> str:
        """Convert scale degree to roman numeral."""
        numerals = ["I", "II", "III", "IV", "V", "VI", "VII"]
        numeral = numerals[degree - 1] if degree <= 7 else str(degree)
        if quality == "m":
            return numeral.lower()
        elif quality == "dim":
            return numeral.lower() + "°"
        return numeral

    def _intervals_to_names(self, intervals: List[int]) -> List[str]:
        """Convert interval numbers to names."""
        names = {0: "R", 1: "b2", 2: "2", 3: "b3", 4: "3", 5: "4",
                 6: "b5", 7: "5", 8: "#5", 9: "6", 10: "b7", 11: "7"}
        return [names.get(i, str(i)) for i in intervals]

    def _get_scale_genres(self, scale_type: str) -> List[str]:
        """Get genres commonly associated with a scale."""
        genre_map = {
            "natural_minor": ["techno", "house", "trance", "dnb"],
            "phrygian": ["dark techno", "psytrance", "industrial"],
            "dorian": ["house", "jazz house", "melodic techno"],
            "harmonic_minor": ["trance", "psytrance", "dark progressive"],
            "mixolydian": ["tech house", "deep house"],
            "lydian": ["ambient", "progressive", "melodic techno"],
            "whole_tone": ["ambient", "experimental"],
            "pentatonic_minor": ["house", "techno", "dnb"],
        }
        return genre_map.get(scale_type, ["various"])

    def _get_scale_mood(self, scale_type: str) -> str:
        """Get the general mood of a scale."""
        mood_map = {
            "major": "bright, happy, uplifting",
            "natural_minor": "dark, melancholic, introspective",
            "harmonic_minor": "exotic, tense, dramatic",
            "dorian": "groovy, jazzy, bittersweet",
            "phrygian": "dark, exotic, aggressive",
            "lydian": "dreamy, ethereal, floating",
            "mixolydian": "funky, bluesy, relaxed",
            "whole_tone": "mysterious, floating, ambiguous",
            "pentatonic_minor": "universal, catchy, emotional",
            "blues": "raw, soulful, expressive",
        }
        return mood_map.get(scale_type, "neutral")
