"""MIDI Pattern Generator - Drum patterns and sequences for electronic music.

Generates ready-to-use MIDI note data that can be sent directly to Ableton.
"""
import random
from typing import Dict, List


# Standard GM Drum Map (used by most drum racks)
DRUM_MAP = {
    "kick": 36,
    "snare": 38,
    "rimshot": 37,
    "clap": 39,
    "hihat_closed": 42,
    "hihat_open": 46,
    "hihat_pedal": 44,
    "tom_low": 45,
    "tom_mid": 47,
    "tom_high": 50,
    "crash": 49,
    "ride": 51,
    "shaker": 69,
    "conga": 63,
    "cowbell": 56,
    "perc_1": 60,
    "perc_2": 61,
}



# Genre-specific drum patterns (positions in 16th notes within 1 bar)
GENRE_PATTERNS = {
    "techno": {
        "standard": {
            "kick": [0, 4, 8, 12],
            "hihat_closed": [2, 6, 10, 14],
            "clap": [4, 12],
            "hihat_open": [14],
        },
        "minimal": {
            "kick": [0, 8],
            "hihat_closed": [4, 6, 10, 12, 14],
            "rimshot": [4],
        },
        "hard": {
            "kick": [0, 3, 4, 8, 11, 12],
            "clap": [4, 12],
            "hihat_closed": [0, 2, 4, 6, 8, 10, 12, 14],
            "hihat_open": [6, 14],
        },
    },
    "house": {
        "standard": {
            "kick": [0, 4, 8, 12],
            "clap": [4, 12],
            "hihat_closed": [0, 2, 4, 6, 8, 10, 12, 14],
            "hihat_open": [2, 10],
            "shaker": [1, 3, 5, 7, 9, 11, 13, 15],
        },
        "deep": {
            "kick": [0, 4, 8, 12],
            "clap": [4, 12],
            "hihat_closed": [2, 6, 10, 14],
            "perc_1": [3, 11],
        },
    },
    "trance": {
        "standard": {
            "kick": [0, 4, 8, 12],
            "clap": [4, 12],
            "hihat_closed": [0, 2, 4, 6, 8, 10, 12, 14],
            "hihat_open": [2, 6, 10, 14],
            "ride": [0, 4, 8, 12],
        },
    },
    "drum_and_bass": {
        "standard": {
            "kick": [0, 10],
            "snare": [4, 14],
            "hihat_closed": [0, 2, 4, 6, 8, 10, 12, 14],
            "hihat_open": [6],
        },
        "amen": {
            "kick": [0, 4, 10],
            "snare": [4, 7, 14],
            "hihat_closed": [0, 2, 6, 8, 10, 12],
            "hihat_open": [4, 14],
        },
    },
}



NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
SCALES = {
    "natural_minor": [0, 2, 3, 5, 7, 8, 10],
    "major": [0, 2, 4, 5, 7, 9, 11],
    "dorian": [0, 2, 3, 5, 7, 9, 10],
    "phrygian": [0, 1, 3, 5, 7, 8, 10],
}


class MIDIPatternGenerator:
    """Generates MIDI patterns optimized for electronic music."""

    def generate_drums(
        self,
        genre: str = "techno",
        variation: str = "standard",
        swing: float = 0.0,
        length_bars: int = 2,
    ) -> Dict:
        """Generate a drum pattern.

        Returns notes in Ableton-ready format:
        {pitch, start_time, duration, velocity}
        """
        genre_data = GENRE_PATTERNS.get(genre, GENRE_PATTERNS["techno"])
        pattern_data = genre_data.get(variation, list(genre_data.values())[0])

        notes = []
        sixteenth = 0.25  # Duration of a 16th note in beats

        for bar in range(length_bars):
            bar_offset = bar * 4.0  # 4 beats per bar

            for drum_name, positions in pattern_data.items():
                pitch = DRUM_MAP.get(drum_name, 36)

                for pos in positions:
                    start = bar_offset + (pos * sixteenth)

                    # Apply swing to even 16th positions
                    if swing > 0 and pos % 2 == 1:
                        start += swing * sixteenth * 0.5

                    # Velocity variation for human feel
                    base_vel = 100 if drum_name == "kick" else 90
                    if drum_name.startswith("hihat"):
                        base_vel = 70 + random.randint(-10, 10)
                    velocity = min(127, max(40, base_vel + random.randint(-8, 8)))

                    # Duration
                    duration = sixteenth * 0.8
                    if drum_name == "kick":
                        duration = sixteenth * 1.5
                    elif drum_name == "hihat_open":
                        duration = sixteenth * 2.0

                    notes.append({
                        "pitch": pitch,
                        "start_time": round(start, 4),
                        "duration": round(duration, 4),
                        "velocity": velocity,
                        "drum": drum_name,
                    })

        return {
            "notes": sorted(notes, key=lambda n: n["start_time"]),
            "clip_length_beats": length_bars * 4.0,
            "genre": genre,
            "variation": variation,
        }


    def generate_bass(
        self,
        key: str = "A",
        scale: str = "natural_minor",
        genre: str = "techno",
        bass_type: str = "sub",
        length_bars: int = 2,
        octave: int = 1,
    ) -> Dict:
        """Generate a bass pattern.

        Bass types:
        - sub: Simple root note pattern (techno/house)
        - acid: 303-style with slides and accents
        - rolling: Continuous 8th/16th note pattern
        - offbeat: Syncopated bass
        """
        # Get root MIDI note
        root_name = key.replace('#', '#').replace('b', 'b')
        if root_name in NOTE_NAMES:
            root_midi = NOTE_NAMES.index(root_name) + (octave + 1) * 12
        else:
            root_midi = 33  # A1 default

        scale_intervals = SCALES.get(scale, SCALES["natural_minor"])
        scale_notes = [root_midi + i for i in scale_intervals]

        notes = []
        beats_per_bar = 4.0

        for bar in range(length_bars):
            offset = bar * beats_per_bar

            if bass_type == "sub":
                # Simple on-beat sub bass
                for beat in range(4):
                    note = scale_notes[0]  # Root
                    if beat == 2 and random.random() > 0.5:
                        note = scale_notes[random.choice([4, 3])]  # Fifth or fourth
                    notes.append({
                        "pitch": note,
                        "start_time": offset + beat,
                        "duration": 0.9,
                        "velocity": 100 + random.randint(-5, 5),
                    })

            elif bass_type == "acid":
                # 16th note acid pattern with accents
                for step in range(16):
                    if random.random() < 0.7:  # 70% note density
                        note_idx = random.choices(
                            range(len(scale_notes)),
                            weights=[4, 1, 2, 1, 3, 1, 2],
                            k=1
                        )[0]
                        accent = random.random() < 0.3
                        notes.append({
                            "pitch": scale_notes[note_idx],
                            "start_time": offset + step * 0.25,
                            "duration": random.choice([0.2, 0.25, 0.5]),
                            "velocity": 110 if accent else 80 + random.randint(-10, 10),
                        })

            elif bass_type == "rolling":
                # Continuous 8th notes
                for step in range(8):
                    note_idx = 0 if step % 4 == 0 else random.choice([0, 0, 2, 4])
                    notes.append({
                        "pitch": scale_notes[note_idx % len(scale_notes)],
                        "start_time": offset + step * 0.5,
                        "duration": 0.45,
                        "velocity": 95 if step % 2 == 0 else 75,
                    })

            elif bass_type == "offbeat":
                # Offbeat syncopated
                positions = [0.5, 1.0, 1.5, 2.5, 3.0, 3.5]
                for pos in positions:
                    if random.random() < 0.8:
                        notes.append({
                            "pitch": scale_notes[random.choice([0, 0, 2, 4])],
                            "start_time": offset + pos,
                            "duration": 0.4,
                            "velocity": 85 + random.randint(-10, 10),
                        })

        return {
            "notes": sorted(notes, key=lambda n: n["start_time"]),
            "clip_length_beats": length_bars * 4.0,
            "key": key,
            "bass_type": bass_type,
        }


    def generate_arpeggio(
        self,
        chord: str = "Am7",
        direction: str = "up",
        rate: str = "1/16",
        octave_range: int = 2,
        length_bars: int = 2,
    ) -> Dict:
        """Generate an arpeggio pattern from a chord.

        Directions: up, down, up_down, random, played
        Rates: 1/4, 1/8, 1/16, 1/32
        """
        from app.utils.music_theory import MusicTheoryEngine
        theory = MusicTheoryEngine()

        chord_notes = theory.get_chord_notes(chord, octave=3)
        base_notes = [n["midi"] for n in chord_notes]

        # Extend across octave range
        all_notes = []
        for oct_offset in range(octave_range):
            for note in base_notes:
                all_notes.append(note + (oct_offset * 12))

        # Rate to beat duration
        rate_map = {"1/4": 1.0, "1/8": 0.5, "1/16": 0.25, "1/32": 0.125}
        step_duration = rate_map.get(rate, 0.25)

        total_beats = length_bars * 4.0
        total_steps = int(total_beats / step_duration)

        # Generate sequence based on direction
        if direction == "up":
            sequence = all_notes
        elif direction == "down":
            sequence = list(reversed(all_notes))
        elif direction == "up_down":
            sequence = all_notes + list(reversed(all_notes[1:-1]))
        elif direction == "random":
            sequence = all_notes[:]
            random.shuffle(sequence)
        else:  # "played" - as written
            sequence = all_notes

        notes = []
        for i in range(total_steps):
            note_midi = sequence[i % len(sequence)]
            velocity = 80 + random.randint(-10, 15)
            velocity = min(127, max(50, velocity))

            notes.append({
                "pitch": note_midi,
                "note_name": theory.midi_to_note(note_midi),
                "start_time": round(i * step_duration, 4),
                "duration": round(step_duration * 0.85, 4),
                "velocity": velocity,
            })

        return {
            "notes": notes,
            "clip_length_beats": total_beats,
            "chord": chord,
            "direction": direction,
            "rate": rate,
        }
