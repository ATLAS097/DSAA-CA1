import string

class FrequencyMap:
    """Encapsulates letter counts and percentage-based operations.
       - counts: internal raw counts
       - percentages() -> mapping A-Z => percent (0-100)
       - top_n(n) -> list of (letter, percent) sorted by (-percent, letter)
       - supports + (merge counts) and - (sum absolute percentage diffs when comparing to another FrequencyMap)
       
    """

    def __init__(self, counts: dict[str,int]=None):
        # normalized to uppercase letters A-Z
        self.counts = {ch: 0 for ch in string.ascii_uppercase}
        if counts:
            for k, v in counts.items():
                k2 = k.upper()
                if k2 in self.counts:
                    self.counts[k2] = int(v)

    @classmethod
    def from_text(cls, text: str):
        counts = {}
        for ch in text:
            if ch.isalpha():
                c = ch.upper()
                counts[c] = counts.get(c, 0) + 1
        return cls(counts)

    @classmethod
    def from_percent_dict(cls, percent_dict: dict[str, float], scale=1000):
        # convert percentages to integer counts by scaling (useful for reference table)
        counts = {k: int(round(v * scale)) for k, v in percent_dict.items()}
        return cls(counts)

    def total(self) -> int:
        return sum(self.counts.values()) or 1

    def percentages(self) -> dict[str, float]:
        tot = self.total()
        return {k: (v / tot) * 100.0 for k, v in self.counts.items()}

    def top_n(self, n:int=5) -> list[tuple[str,float]]:
        pct = self.percentages()
        items = sorted(pct.items(), key=lambda it: (-it[1], it[0]))
        return items[:n]

    def __add__(self, other:'FrequencyMap') -> 'FrequencyMap':
        res = FrequencyMap()
        for k in self.counts:
            res.counts[k] = self.counts[k] + other.counts.get(k, 0)
        return res

    def __sub__(self, other:'FrequencyMap') -> float:
        """Return sum of absolute differences between percentage distributions."""
        a_pct = self.percentages()
        b_pct = other.percentages()
        s = 0.0
        for k in a_pct:
            s += abs(a_pct[k] - b_pct.get(k, 0.0))
        return s

    def items(self):
        return self.counts.items()

    def __str__(self):
        pct = self.percentages()
        parts = [f"{k}:{v:.2f}%" for k, v in sorted(pct.items())]
        return "FrequencyMap(" + ", ".join(parts) + ")"
