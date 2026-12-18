"""Chiptune melody generator over a chord progression."""
import random
from dataclasses import dataclass

SCALES = {
    "major": [0, 2, 4, 5, 7, 9, 11],
    "minor": [0, 2, 3, 5, 7, 8, 10],
    "pentatonic": [0, 2, 4, 7, 9],
}
NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
PROGRESSIONS = [[0, 4, 5, 3], [0, 5, 3, 4], [5, 3, 0, 4], [0, 3, 4, 4]]

def note_name(midi):
    return f"{NOTE_NAMES[midi % 12]}{midi // 12 - 1}"

def frequency(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)

@dataclass
class Note:
    midi: int
    start: float   # in beats
    length: float  # in beats
    @property
    def name(self): return note_name(self.midi)
    @property
    def hz(self): return frequency(self.midi)

@dataclass
class Tune:
    root: int = 60  # middle C
    scale: str = "pentatonic"
    seed: int = 31
    bars: int = 4
    def chord_root(self, degree):
        steps = SCALES[self.scale]
        return self.root + steps[degree % len(steps)] + 12 * (degree // len(steps))
    def generate(self):
        rng = random.Random(self.seed)
        progression = rng.choice(PROGRESSIONS)
        steps = SCALES[self.scale]
        notes, beat = [], 0.0
        degree = rng.randrange(len(steps))
        for bar in range(self.bars):
            chord = progression[bar % len(progression)]
            chord_degrees = {chord % len(steps), (chord + 2) % len(steps),
                             (chord + 4) % len(steps)}
            bar_beat = 0.0
            while bar_beat < 4:
                length = rng.choice([0.5, 0.5, 1.0, 1.0, 1.5])
                length = min(length, 4 - bar_beat)
                # Melody walks the scale, landing on chord tones on beats.
                degree += rng.choice([-2, -1, -1, 0, 1, 1, 2])
                degree = max(0, min(len(steps) * 2 - 1, degree))
                if bar_beat == int(bar_beat) and degree % len(steps) not in chord_degrees:
                    degree = min(range(len(steps) * 2),
                                 key=lambda d: (d % len(steps) not in chord_degrees,
                                                abs(d - degree)))
                midi = self.root + steps[degree % len(steps)] + 12 * (degree // len(steps))
                if rng.random() > 0.12:  # occasional rest
                    notes.append(Note(midi, beat + bar_beat, length))
                bar_beat += length
            beat += 4
        return notes, progression
    def bass_line(self, progression):
        return [Note(self.chord_root(d) - 12, bar * 4.0, 4.0)
                for bar, d in enumerate(progression * (self.bars // len(progression) + 1))][:self.bars]
    def piano_roll(self, notes, width=64):
        if not notes:
            return "(silence)"
        low = min(n.midi for n in notes); high = max(n.midi for n in notes)
        total = max(n.start + n.length for n in notes)
        rows = []
        for midi in range(high, low - 1, -1):
            row = [" "] * width
            for note in notes:
                if note.midi == midi:
                    start = int(note.start / total * (width - 1))
                    end = int((note.start + note.length) / total * (width - 1))
                    for x in range(start, max(start + 1, end)):
                        row[x] = "#"
            rows.append(f"{note_name(midi):>4} |" + "".join(row))
        return "\n".join(rows)

if __name__ == "__main__":
    tune = Tune()
    notes, progression = tune.generate()
    print(f"Scale: {tune.scale}  Progression degrees: {progression}")
    print(tune.piano_roll(notes))
    print("\nFirst notes:", ", ".join(
        f"{n.name}({n.hz:.0f}Hz,{n.length}b)" for n in notes[:10]))
    print("Bass line:", ", ".join(n.name for n in tune.bass_line(progression)))
    print(f"Total melody notes: {len(notes)} over {tune.bars} bars")
