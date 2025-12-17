import re
from re import Pattern


class SentenceTokenizer:
    
    def tokenize(self, text: str) -> list[str]:
        sentence_end_re: Pattern = re.compile(r'([.!?]+)\s+')
        splits: list[str] = sentence_end_re.split(text)
        sentences: list[str] = []
        for i in range(0, len(splits)-1, 2):
            sentences.append((splits[i] + splits[i+1]).strip())
        if len(splits) % 2 == 1:
            sentences.append(splits[-1].strip())
            
        return sentences